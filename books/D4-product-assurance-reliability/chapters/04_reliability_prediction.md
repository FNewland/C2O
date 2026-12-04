# Chapter 4 — Reliability Prediction and Its Limits

> **Recommended background.** Chapters 2 and 3 of this book. Primary documents: ECSS-Q-ST-30C Rev.1, *Dependability*; ECSS-Q-HB-30-08A, *Components reliability data sources and their use* (2011, now marked obsolete by ECSS); MIL-HDBK-217F Notice 2, *Reliability Prediction of Electronic Equipment* (1995); Jacklin, *Small-Satellite Mission Failure Rates* (NASA/TM-2018-220034); Kaminskiy, *CubeSat Data Analysis* (NASA GSFC, 2015); NASA/TM-2014-218261, *COTS Components in Spacecraft Systems: Understanding the Risk*.

Chapter 3 found that EOSAT-1 has a probability of 0.830 of still imaging and downlinking after three years. This chapter asks what that number means, where its inputs come from, and how far it can be trusted. It describes how reliability predictions are made, from parts-count estimates to parts-stress models with their temperature, stress and quality factors, and how a system requirement is allocated to subsystems. It then sets the prediction against the open record of small-satellite missions, with honest confidence intervals, and finds a gap of an order of magnitude in unreliability. The chapter's conclusion is a practical one: predictions remain the right tool for comparing architectures, for setting derating and parts policy, and for allocating requirements, and a poor basis for promising a probability of mission success to a customer.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe parts-count and parts-stress prediction, and the data sources available: handbook models, supplier data and field data.
2. Adjust a planning failure rate for temperature with the Arrhenius model, and estimate the effect of operating temperature on EOSAT-1's predicted reliability.
3. Explain the documented limits of handbook prediction: dated models, unmodelled workmanship and design faults, and the absence of infant mortality from constant-rate models.
4. Compare predicted reliability with open field data for small satellites, with confidence intervals, and update a planning rate with field experience by Bayes' rule.
5. Allocate a system reliability requirement to subsystems by equal and by weighted apportionment, and state when a prediction is worth doing and when it is not.

---

## 4.1 Why predict at all

ECSS-Q-ST-30C Rev.1 makes reliability prediction one of the dependability analyses a project performs, alongside FMECA and fault tree analysis, and uses its results to support design decisions, the allocation of requirements and the identification of critical items [ECSS-Q-ST-30C-R1]. A prediction is useful long before any hardware exists. At Phase A it compares candidate architectures (one OBC or two; three wheels or four). At Phase B it allocates the system requirement to subsystems and tells each subsystem lead what to aim for. At Phase C it checks the detailed design and shows where derating, a better part grade or a spare would buy the most. In every case the prediction is used *comparatively*: what matters is the difference between two options computed the same way.

A prediction is also used *absolutely*, as a statement to a customer that the mission has a stated probability of success, and that use is far weaker. An absolute prediction is only as good as its failure rates, its model of the system and its assumption that the hardware is built and operated as designed. Section 4.5 shows that for small spacecraft the third assumption fails often enough to dominate everything else.

The distinction runs through the chapter. Most of the methods are sound for the comparative purpose. Their limits matter when someone reads the result as a forecast.

## 4.2 Data sources

### 4.2.1 Handbook models

The best-known source of failure rates for electronic parts is MIL-HDBK-217F, *Reliability Prediction of Electronic Equipment*, issued by the US Department of Defense in December 1991 and last changed by Notice 2 of 28 February 1995 [MIL-HDBK-217F-N2]. It is approved for public release with unlimited distribution, and it remains widely available and widely used thirty years after its last update. It provides two methods: a parts-count method for early design, using generic failure rates by part family and environment, and a parts-stress method for detailed design, in which each part's rate is a base rate multiplied by factors for temperature, electrical stress, quality level, environment and other influences (§4.3). Its environments include a space-flight category, described as a vehicle in neither powered flight nor atmospheric re-entry, which covers satellites [MIL-HDBK-217F-N2, Table 3-2].

*[Source: MIL-HDBK-217F-N2 (identifier, dates, distribution statement, environment definition), verified 2026-12-01; SOURCES.md]*

The handbook's limits are widely discussed. Its models have not been changed since 1995, so they predate many of the part technologies, packages and manufacturing processes in use today. It models only part failures, so a design error, a workmanship defect, a software fault or an interface problem contributes nothing to its predictions. And its rates are constant, so it cannot represent infant mortality or wear-out. Newer methodologies that model the physics of failure and the influence of manufacturing and use processes exist; this edition does not use them, because their documentation could not be verified in time.

This book does not reproduce the handbook's tables. Its base rates and factor tables are long, specific to part families and quality levels, and easy to misapply; a reader who needs a parts-stress prediction for a real board should work from the handbook itself, or from the supplier's data. The method, which is what a PA engineer needs to understand and review, is set out in §4.3 using factors derived from physics.

### 4.2.2 Supplier data, heritage and field returns

The second source is the supplier. A unit supplier may quote an MTBF from its own prediction (often a handbook calculation for its board), from accelerated life tests, or from field returns. Each has a different meaning. A handbook MTBF carries all the limits above. A test-based MTBF is a statistical lower bound whose confidence depends on the test hours and failures (Chapter 7). A field-return MTBF counts units returned as failed against units shipped and hours operated, and is only as good as the supplier's knowledge of how many units are still operating and how many failures were never reported.

For space units the most valuable supplier data is flight heritage: the number of units flown, their accumulated hours in orbit, and the number of in-orbit failures. Heritage data is still subject to the caveats of field data, and a supplier's heritage claim must be read carefully. A unit "with flight heritage" may have flown once, for a few weeks, in a different configuration. ECSS-Q-ST-20-10C, on the use of off-the-shelf items, sets out how a project assesses such claims [ECSS-Q-ST-20-10C]; Chapter 15 applies it to EOSAT-1's bought-in units.

The third source is the project's own field data: the in-orbit records of its earlier missions and those of similar missions, which §4.5 and §4.6.3 use.

### 4.2.3 ECSS-Q-HB-30-08A and its status

ECSS published a handbook, ECSS-Q-HB-30-08A, *Components reliability data sources and their use*, in January 2011, to help projects choose and apply failure-rate data [ECSS-Q-HB-30-08A]. ECSS's own 2023 training material on the dependability branch lists it as obsolete [ECSS-L2-Q30-2023]. This book cites it for its subject, the choice and use of reliability data sources, and treats it as historical rather than current guidance. In the absence of a current ECSS handbook, the practice for a European project is to agree the data sources with the customer in the dependability plan and to state, for each failure rate, where it came from.

### 4.2.4 The C2O planning table and the SpaceCDF heritage chain

The failure rates used in Chapters 2 and 3 come from neither a handbook nor a supplier. The C2O planning table, `design/configs/reliability_rates.yaml`, describes itself as a set of order-of-magnitude CubeSat planning values chosen so that a single-string 3U CubeSat sits near 0.8–0.9 probability of surviving its first year, and states that its values are not quotations of MIL-HDBK-217F or any datasheet; a team is expected to replace a rate with the supplier's figure as soon as it has one [EXTENSION X2]. The table is therefore a calibrated guess, and its calibration target (first-year survival of 0.8–0.9) is itself far above the field record of §4.5.

SpaceCDF, the concurrent design tool that shares this repository, contains a second, cruder estimate: a Tier-2 "FMECA-lite" agent that multiplies one heritage failure rate per subsystem in series (`design/packages/spacecdf-agents/.../tier2/reliability.py`). Its rates, in failures per $10^6$ h, are 2.5 for EPS, 3.0 for AOCS, 1.5 for TT&C, 2.0 for OBDH, 0.5 for thermal, 4.0 for propulsion, 0.1 for structure and 3.0 for payload, attributed in the code to a closed textbook and the military handbook. The agent defines a redundancy factor but does not apply it. For EOSAT-1 over three years it gives a system failure rate of 16.6 per $10^6$ h, an MTBF of 60 241 h, and $R(3\,\mathrm{y})=0.646$; without propulsion, $R(3\,\mathrm{y})=0.718$ (analysis/ch04_prediction.py, 4D).

*[Source: design/configs/reliability_rates.yaml (header); design/.../tier2/reliability.py; analysis/ch04_prediction.py (4D)]*

Two predictions of the same spacecraft from the same repository therefore differ by 0.184 in reliability at three years (0.830 against 0.646), and the difference comes from three choices: block-level against subsystem-level rates, credit for redundancy, and whether propulsion is in the chain. Neither prediction is wrong for its purpose; the Tier-2 chain is a Phase 0 screening figure and the block diagram a Phase B analysis. The PA lesson is procedural. Every reliability number shown at a review must carry its method, its data source and its boundary, or the board will compare numbers that cannot be compared.

## 4.3 Parts count and parts stress

### 4.3.1 Base rate and $\pi$-factors

In a **parts-count** prediction the failure rate of a board or unit is the sum, over part types $i$, of the number of parts $N_i$ times a generic failure rate $\lambda_{g,i}$ for that type in the intended environment, times a quality factor $\pi_{Q,i}$:

$$\lambda_{\mathrm{unit}}=\sum_i N_i\,\lambda_{g,i}\,\pi_{Q,i}$$

The method needs only a parts list and is suitable for Phase B, when the design is known by its bill of materials but not by its operating stresses.

In a **parts-stress** prediction each part's rate is computed from a base rate and a set of multiplicative factors:

$$\lambda_p=\lambda_b\prod_k\pi_k$$

Typical factors are $\pi_T$ for temperature, $\pi_S$ or $\pi_V$ for electrical stress (the ratio of applied to rated voltage, current or power), $\pi_Q$ for quality level, $\pi_E$ for environment, and family-specific factors for complexity, package or construction [MIL-HDBK-217F-N2]. The unit rate is the sum of the part rates, and the system is assembled from units in the block diagram of Chapter 3. The structure has a reasoning behind it. Each factor represents a physical or statistical effect, the effects are assumed independent, and independence makes them multiply.

The structure also explains why parts-stress prediction is valuable even when its absolute numbers are doubtful. The factors show which levers move a part's rate: lower temperature, lower electrical stress and higher quality grade. Derating (Chapter 10) is the deliberate use of the stress factor, and thermal design to keep electronics cool is the deliberate use of the temperature factor. A parts-stress analysis that shows a board's rate dominated by three hot power transistors tells the designer where to put the heat sink, whatever the absolute number.

### 4.3.2 The temperature factor

Many failure mechanisms in semiconductors and passive parts are thermally activated chemical or diffusion processes, whose rate follows the Arrhenius law:

$$k(T)=A\,\exp\left(-\frac{E_a}{k_B T}\right)$$

where $E_a$ is an activation energy, $k_B=8.617\times10^{-5}$ eV/K is the Boltzmann constant and $T$ is the absolute temperature. If the failure rate is proportional to the rate of the underlying process, the ratio of failure rates at two temperatures, the **acceleration factor**, is

$$\mathrm{AF}=\frac{\lambda(T)}{\lambda(T_{\mathrm{ref}})}=\exp\left[\frac{E_a}{k_B}\left(\frac{1}{T_{\mathrm{ref}}}-\frac{1}{T}\right)\right]$$

This is the form of the temperature factor in most handbook models, and the basis of accelerated life testing (Chapter 7). The activation energy depends on the mechanism; it is not a property of a part. Values of a few tenths of an electronvolt to about one electronvolt are typical of the mechanisms such models represent, and the factor is very sensitive to the value chosen. A prediction that uses one activation energy for a whole board is a simplification, which is acceptable for comparing two thermal designs but not for a precise rate.

### 4.3.3 Worked example: temperature adjustment of the PDM planning rate

**Inputs.**

- Planning rate of one PDM path: 750 FIT, half of the C2O `eps` rate [EXTENSION X2, assumed split], taken to apply at a reference temperature of 25 °C [ASSUMPTION: the planning table states no reference temperature; 25 °C is assumed].
- Board temperatures: the EPS boards sit in the avionics stack, modelled as the `obc` node of the thermal network (`tcs.yaml`: "OBC / avionics stack", initial 15 °C), whose nominal range in the thermal model is +10 to +20 °C. The monitoring limits for the same node (`mcs/limits.yaml`, parameter 0x0406) are yellow-high 60 °C and red-high 70 °C.
- Activation energies 0.3, 0.5 and 0.7 eV [ASSUMPTION: a sensitivity range, not values for any specific part].

**Method.** Compute AF from the Arrhenius expression with $T_{\mathrm{ref}}$ = 298.15 K for each board temperature and activation energy, and scale the planning rate.

**Results** (analysis/ch04_prediction.py, 4E). Table 4.1 gives the acceleration factors.

**Table 4.1** — Arrhenius acceleration factor relative to 25 °C for the EOSAT-1 avionics stack temperatures.

| $E_a$ (eV) | 10 °C | 20 °C | 60 °C (yellow-high) | 70 °C (red-high) |
|---|---|---|---|---|
| 0.3 | 0.539 | 0.819 | 3.410 | 4.624 |
| 0.5 | 0.357 | 0.718 | 7.725 | 12.834 |
| 0.7 | 0.236 | 0.628 | 17.502 | 35.619 |

*[Source: analysis/ch04_prediction.py (4E)]*

With $E_a$ = 0.5 eV the PDM path's 750 FIT becomes 382 FIT at 15 °C and 5794 FIT at 60 °C. If the four avionics blocks of the RBD (EPS control, PDM pair, OBC pair and transponder pair) all ran continuously at the 60 °C yellow limit with this activation energy, EOSAT-1's three-year reliability would fall from 0.830 to 0.6433.

**Checks.** At $T=T_{\mathrm{ref}}$ the factor is 1, and it rises monotonically with temperature and with $E_a$, as the table shows. A hand check: for $E_a$ = 0.5 eV between 298.15 K and 333.15 K, $E_a/k_B$ = 5802 K and $(1/298.15-1/333.15)$ = $3.524\times10^{-4}$ K⁻¹, giving AF = $e^{2.045}$ = 7.73, as tabulated (4H). Dimensionally the exponent is (eV)/(eV K⁻¹) × K⁻¹, which is dimensionless.

The example makes two points for PA. The first is that thermal design is a reliability input: the difference between running the avionics at 15 °C and at 60 °C is worth as much, in this model, as the entire redundancy architecture. S2, *Spacecraft Thermal Control*, predicts the avionics temperatures, and the dependability analysis should use its predictions in place of the room temperature that a planning rate assumes without saying so. The second is that the uncertainty in the activation energy swamps the precision of the calculation: at 60 °C the factor is anywhere from 3.4 to 17.5 depending on a parameter that the project does not know. A parts-stress prediction is most useful as a comparison between two thermal designs at the same assumed activation energy, which is how this book uses it.

## 4.4 Allocation of a reliability requirement

A system reliability requirement must be divided among the subsystems so that each lead has a target. The product of the allocations must not fall below the system requirement. Allocation is done early, before the design is detailed, and revised as predictions improve.

**Equal apportionment.** With $n$ subsystems in series and a system requirement $R^*$, give each the same target:

$$R_i^*=\left(R^*\right)^{1/n}$$

The method is simple and ignores the fact that some subsystems are inherently harder to make reliable than others.

**Weighted (ARINC-type) apportionment.** Give each subsystem a share of the allowed system failure rate in proportion to its predicted or estimated failure rate. With constant-rate subsystems, $R^*=\exp(-\lambda^*T)$ and weights $w_i=\lambda_i/\sum_j\lambda_j$,

$$R_i^*=\left(R^*\right)^{w_i}$$

so that $\prod_iR_i^*=R^*$ exactly. Subsystems with high predicted rates receive looser targets. The method rewards realism in the predictions and needs a first estimate of each subsystem's rate. For subsystems with redundancy, whose reliability is not exponential, an equivalent rate $\lambda_i=-\ln R_i/T$ at the mission time serves.

### 4.4.1 Worked example: allocating $R(3\,\mathrm{y})\ge0.80$ to EOSAT-1's subsystems

**Inputs.** System requirement $R^*=0.80$ at three years [EXTENSION X1]. Six subsystems, formed by grouping the 18 blocks of Table 3.4: structure, harness and thermal; EPS (control, PDM pair, battery, wings, body panels); OBDH (OBC pair); TT&C (transponder pair, patch release); AOCS (wheels, star cameras, magnetometer, magnetorquers, gyro unit, CSS); payload. Predicted subsystem reliabilities are the products of their blocks.

**Method.** Equal apportionment with $n=6$; ARINC apportionment with weights from the equivalent rates of the predicted subsystem reliabilities.

**Results** (analysis/ch04_prediction.py, 4C). Equal apportionment gives every subsystem a target of $0.80^{1/6}=0.9635$. Table 4.2 compares the predictions with both allocations.

**Table 4.2** — Allocation of $R(3\,\mathrm{y})\ge0.80$ to EOSAT-1's six subsystems.

| Subsystem | Predicted $R$(3 y) | ARINC weight | ARINC target | Margin over ARINC target | Meets equal target (0.9635)? |
|---|---|---|---|---|---|
| Structure, harness, thermal | 0.9958 | 0.023 | 0.9950 | +0.0008 | yes |
| EPS | 0.9494 | 0.279 | 0.9396 | +0.0098 | no |
| OBDH | 0.9992 | 0.004 | 0.9990 | +0.0002 | yes |
| TT&C | 0.9760 | 0.131 | 0.9713 | +0.0047 | yes |
| AOCS | 0.9246 | 0.422 | 0.9102 | +0.0144 | no |
| Payload | 0.9740 | 0.141 | 0.9689 | +0.0051 | yes |
| **Product** | **0.8303** | 1.000 | **0.8000** | | |

*[Source: analysis/ch04_prediction.py (4C)]*

![Figure 4.1](figures/out/fig_d4_04_1_allocation.png)

**Figure 4.1** — Predicted subsystem reliabilities of EOSAT-1 at three years against the equal apportionment (0.9635 each) and the ARINC-type apportionment of $R(3\,\mathrm{y})\ge0.80$. Under equal apportionment the EPS and AOCS miss their targets while OBDH has a large surplus; ARINC apportionment moves the surplus to where the failure rate is.

*[Source: figures/scripts/fig_d4_04_1_allocation.py; analysis/ch04_prediction.py (4C)]*

**Checks.** The product of the ARINC targets is 0.8000, as the method guarantees. The product of the predictions is 0.8303, the Chapter 3 value, which confirms that the grouping lost no block. The weights sum to one.

**Reading the result.** Equal apportionment would declare the EPS and the AOCS non-compliant while the system as a whole meets its requirement with margin, and would invite the AOCS lead to add redundancy to meet an arbitrary target. The ARINC allocation avoids this, and the margins it leaves show where the system's 0.030 of margin sits. Because $\ln R_i-\ln R_i^*=w_i\ln(R_s/R^*)$, each subsystem holds a share of the system margin equal to its weight: 0.422 in the AOCS and 0.279 in the EPS. Allocation from the prediction itself has a weakness, which is that it can only pass a design whose prediction already meets the requirement. Its proper use is at Phase A, with heritage or parametric rates, to set targets before the design exists; at Phase B and C it becomes a bookkeeping device that shows each subsystem lead how much of the system margin they hold. The AOCS lead holds the most, which is why the magnetometer decision of Chapter 3 (§3.8.4) belongs in the AOCS lead's margin discussion.

## 4.5 Prediction against the record

### 4.5.1 Small-satellite failure fractions, 2000–2016

Jacklin's NASA Ames study of small-satellite missions from 2000 to 2016 found that 41.3 % failed or partly failed: 24.2 % were total mission failures, 11 % partial failures and 6.1 % launch-vehicle failures [JACKLIN-2019]. The study split the period in two. From 2000 to 2008, with about 15 launches a year, 28.6 % failed or partly failed; from 2009 to 2016, with about 48 a year, 42.6 % did. Counting partial successes as successes, the later figure drops to 38.2 %. The study presumes failure for missions that left no published record of success, so its fractions lean high.

*[Source: JACKLIN-2019, abstract]*

The report's yearly table (Table 3 of the report), summed by period, gives 139 missions for 2000–2008 with 40 failed or partly failed (28.8 %), and 383 missions for 2009–2016 with 160 failed or partly failed (41.8 %). Neither total reproduces the percentages quoted in the report's text, 28.6 % and 42.6 %; the report does not say how those were formed, and an average of the yearly percentages comes closer for the later period. This chapter uses 40 of 139 for the earlier period and 163 of 383, the count that corresponds to the quoted 42.6 %, for the later one. With the table's 160 the later fraction is 0.418, its Wilson interval [0.369, 0.468], and the rise between the periods still has $z$ = 2.70 ($p$ = 0.007), so no conclusion below depends on the choice.

A failure fraction from a finite sample needs a confidence interval. For $x$ failures in $n$ missions, the **Wilson score interval** at confidence $1-\alpha$ is

$$\frac{\hat p+\frac{z^2}{2n}\pm z\sqrt{\frac{\hat p(1-\hat p)}{n}+\frac{z^2}{4n^2}}}{1+\frac{z^2}{n}}$$

with $\hat p=x/n$ and $z$ the standard normal quantile ($z$ = 1.960 for 95 %). The **Clopper–Pearson interval** is exact, built from the binomial distribution itself, and somewhat wider. Its bounds are quantiles of beta distributions: the lower bound is the $\alpha/2$ quantile of $\mathrm{Beta}(x,n-x+1)$ and the upper bound the $1-\alpha/2$ quantile of $\mathrm{Beta}(x+1,n-x)$.

**Results** (analysis/ch04_prediction.py, 4B). For 2009–2016, 163/383 = 0.426, Wilson 95 % interval [0.377, 0.476], Clopper–Pearson [0.376, 0.477]. For 2000–2008, 40/139 = 0.288, Wilson [0.219, 0.368], Clopper–Pearson [0.214, 0.371]. With partial successes counted as successes, 146/383, Wilson [0.334, 0.431].

Was the rise from the first period to the second real, or could it be chance? A two-proportion test pools the two samples ($\hat p$ = 0.389) and computes

$$z=\frac{\hat p_2-\hat p_1}{\sqrt{\hat p(1-\hat p)\left(\frac{1}{n_1}+\frac{1}{n_2}\right)}}$$

which gives a difference of 0.138, $z$ = 2.85 and a two-sided $p$-value of 0.0043. Fisher's exact test on the 2 × 2 table gives $p$ = 0.0045. The rise is very unlikely to be chance. Its cause is a different question: Jacklin associates it with the rising launch rate, and the later period contains many more first-time university teams, but the data do not separate those explanations.

![Figure 4.2](figures/out/fig_d4_04_2_jacklin.png)

**Figure 4.2** — Fraction of small-satellite missions that failed or partly failed, 2000–2008 and 2009–2016 (Jacklin 2019), with 95 % Wilson and Clopper–Pearson intervals. The intervals do not overlap, and the two-proportion test gives $p$ = 0.0043.

*[Source: figures/scripts/fig_d4_04_2_jacklin.py; analysis/ch04_prediction.py (4B); JACKLIN-2019]*

Other open studies agree in direction. Villela and co-authors, in a statistical overview of the first thousand CubeSats, report a success rate of about 75 % excluding launch failures and an improving trend [VILLELA-2019]. Swartwout's census of the first hundred CubeSats documents the early record [SWARTWOUT-2013]. The numbers differ with definitions (what counts as success, whether launch failures are included, how silent missions are treated), and none is directly comparable with a reliability at a fixed mission time. All of them are far from the predictions of Chapter 3.

### 4.5.2 CubeSat survival after launch

The GSFC analysis of Chapter 2 gives the survival curve directly: a launch success of 0.646 (survival of the first day, from 62 successes in 96 records with an end date), a Kaplan–Meier median life of 110 days, and approximate survival of 0.60, 0.34 and 0.19 at 30, 365 and 1000 days [KAMINSKIY-GSFC-2015]. The report also fits a Weibull regression on mass and finds shorter median lives for heavier spacecraft in its sample, a result it presents as a better fit than the single Weibull, though on only 21 records.

*[Source: KAMINSKIY-GSFC-2015, §6.2–6.4]*

A constant-rate model cannot reproduce this curve, a fact easy to show. An exponential with the observed median of 110 days has $\lambda=\ln2/110$ per day and gives $R(365\,\mathrm{d})=0.100$, against the observed 0.34; an exponential matched to the one-year survival of 0.34 would have a median of 235 days, against the observed 110. No single constant rate matches both, because the true hazard falls with time (Chapter 2, §2.5). This matters for prediction: every model in a parts-count or parts-stress handbook is constant-rate, so a prediction built from them describes, at best, the flat bottom of the bathtub and nothing of the early failures that dominate the record.

### 4.5.3 Where the failures come from

If the predicted constant-rate part failures are a small share of what happens in orbit, what is the rest? The open studies used in this book do not give a breakdown by cause that can be cited with confidence: the GSFC report defines failure categories (communication, power, mechanical, CPU, attitude control, software, debris, launcher and uncategorised) but gives no counts for them [KAMINSKIY-GSFC-2015, §3], and the other subsystem attributions found in the planning pass could not be verified in time. Two NASA sources speak to mechanisms rather than counts.

The NASA Engineering and Safety Center's study of commercial components found that part quality dominates reliability on long missions, and that testing at board or box level does not replace screening at part level; it recommends screening to EEE-INST-002 [NASA-TM-2014-218261]. The NASA Small Spacecraft Systems Virtual Institute's reliability knowledge base records common-mode failures of commercial parts and identifies workmanship as a frequent root cause of small-spacecraft failures [SSRI-KB]. Langer and Bouwmeester's analysis of 178 CubeSats treats dead-on-arrival spacecraft, those never heard from after deployment, as a category of its own and compares developers' beliefs about failure causes with the mission data [LANGER-BOUWMEESTER-2016].

*[Source: NASA-TM-2014-218261; SSRI-KB; LANGER-BOUWMEESTER-2016, abstract]*

Read together, these point to causes that a handbook prediction leaves out by construction: unscreened parts with defects that escape lot testing, workmanship defects in solder joints, crimps and connectors, design errors at interfaces, software and parameter errors, and too little system-level testing before launch to expose any of them. The constant-rate prediction may describe the failures it models well enough; those failures are a small part of what ends missions. Chapters 7 (functional test time), 9 (parts selection and screening), 13 (workmanship), 14 (software PA) and 15 (nonconformance control) address the rest.

## 4.6 EOSAT-1: prediction, allocation and the field-data gap

### 4.6.1 Worked example: the size of the gap

**Inputs.** EOSAT-1's predicted reliability from Chapter 3: 0.930 at one year and 0.830 at three years. The GSFC Weibull ($\beta$ = 0.54, $\eta$ = 200.25 d) and Kaplan–Meier one-year survival (about 0.34) of launched CubeSats, and the launch success of 0.646 [KAMINSKIY-GSFC-2015].

**Method.** Compare the one-year values directly, then fold in the launch success, and express the gap as a ratio of unreliabilities.

**Results** (analysis/ch04_prediction.py, 4A). Predicted one-year reliability 0.930; GSFC Weibull 0.251; Kaplan–Meier about 0.34. Including the first-day survival of 0.646, the record gives 0.162 (Weibull) or 0.220 (Kaplan–Meier) for the probability that a CubeSat deployed in orbit is still working a year later. The unreliability at one year from the Kaplan–Meier curve (0.66) is 9.4 times the predicted unreliability (0.070).

**Checks.** The prediction starts at 0.9799 at $t=0$ (the one-shot events alone); the field curves start at 1 by definition and include the first-day failures only when multiplied by the launch success. Figure 4.3 shows both, with the single-string prediction for comparison: even with no redundancy at all, EOSAT-1's prediction stays far above the field curves.

![Figure 4.3](figures/out/fig_d4_04_3_prediction_vs_field.png)

**Figure 4.3** — EOSAT-1's predicted survival (redundant and single string, from the Chapter 3 RBD) against the survival of launched CubeSats: the GSFC Weibull fit, the approximate Kaplan–Meier points and, for contrast, an exponential with the same 110-day median. The prediction and the record differ by an order of magnitude in unreliability at one year.

*[Source: figures/scripts/fig_d4_04_3_prediction_vs_field.py; analysis/ch04_prediction.py (4A); KAMINSKIY-GSFC-2015]*

The comparison is not like for like, and it would be wrong to conclude that EOSAT-1 has a 25 % chance of surviving a year. The field population mixes first-time student teams with experienced developers, 1U technology demonstrators with operational spacecraft, and missions with almost no system test with missions that had months of it. EOSAT-1's design, with cold spares, a rad-tolerant OBC and a protoflight test campaign, places it towards the better end of that population. The gap does show something the prediction cannot: that most of the risk to a CubeSat mission lies outside the model, in the processes by which the spacecraft is built and verified, which the remaining PA disciplines of this book control.

### 4.6.2 Worked example: updating a planning rate with field experience

When a team has field experience of a unit type, Bayes' rule combines it with the planning rate in a way that weights each by its evidence. For a constant failure rate $\lambda$, the gamma distribution is the conjugate prior: if the prior on $\lambda$ is $\mathrm{Gamma}(a_0,b_0)$, with mean $a_0/b_0$, and the field experience is $k$ failures in $t$ unit-hours (a Poisson observation), the posterior is

$$\lambda\mid\mathrm{data}\sim\mathrm{Gamma}\left(a_0+k,\;b_0+t\right)$$

with posterior mean $(a_0+k)/(b_0+t)$. The prior acts like $a_0$ failures observed in $b_0$ hours of earlier experience.

**Inputs** (illustrative field data). Prior: the C2O transceiver rate of 2000 FIT, expressed as a gamma prior with shape $a_0$ = 2 [ASSUMPTION: a weak prior, equivalent to two failures' worth of evidence], so $b_0=a_0/\lambda_0=10^6$ h. Field data: one failure in 40 unit-years (350 640 h) of transceivers of the same model on earlier missions [ASSUMPTION: illustrative values].

**Results** (analysis/ch04_prediction.py, 4F). Posterior shape 3 and rate parameter 1 350 640 h; posterior mean 2221 FIT; posterior 90 % upper bound 3941 FIT (the prior's 90 % upper bound was 3890 FIT). The field data alone (maximum likelihood) would give 2852 FIT.

**Checks.** The posterior mean lies between the prior mean (2000 FIT) and the field estimate (2852 FIT), closer to the prior because the prior carries two failures' worth of evidence and the data one. With $a_0\to0$ and $b_0\to0$ the posterior mean tends to the maximum-likelihood estimate $k/t$, as it should.

The method gives a disciplined way to replace planning rates as evidence accumulates, and to carry the uncertainty along. Its weakness is the same as the field data's: the 40 unit-years must be relevant to EOSAT-1's environment and operation, and they will usually include the early failures that a constant-rate model was never meant to describe.

### 4.6.3 When a prediction is still worth doing

ECSS-Q-ST-30C Rev.1 requires reliability analyses because they support design decisions, and those decisions are comparative. For EOSAT-1 the predictions of Chapters 3 and 4 have already done useful work. They showed that the cold spares raise three-year reliability from 0.629 to 0.830; that six single-string blocks carry three quarters of the predicted unreliability, which set the critical-item list of Chapter 1; that a second magnetometer would buy 0.022; that the solar-wing assumption depends on the definition of mission success; and that running the avionics hot could erase the benefit of every spare. None of these conclusions depends much on whether the planning rates are right in absolute terms, because each compares two configurations computed the same way.

A prediction should not be presented as the probability of mission success. At PDR and CDR the PA function should present it with its method, data sources and boundary stated, alongside the field record, and should say plainly that the record is the better guide to absolute risk for a spacecraft of this class.

**Design-review finding D4-DR-03: basis of the reliability requirement.** The proposed requirement $R(3\,\mathrm{y})\ge0.80$ [EXTENSION X1] is met with a margin of 0.030 on C2O planning rates that the table itself marks unverified, under boundary assumptions (§3.8.3) each of which moves the result by about 0.02, and at an assumed avionics temperature that the planning rates do not state. The field record for the class is an order of magnitude worse in unreliability. Options:

1. *Keep X1 as a prediction-basis requirement* and label it so in the requirement text ("by analysis per ECSS-Q-ST-30C Rev.1, on the agreed failure-rate data"), so that it serves architecture decisions and is not read as a forecast.
2. *Add process requirements that address the field gap*: a minimum number of hours of powered system-level functional test before shipment (Chapter 7 derives the number), part screening for the critical items (Chapter 9) and workmanship certification for flight soldering and crimping (Chapter 13).
3. *Replace the planning rates* for the six dominant blocks with supplier or heritage data before PDR, using the update of §4.6.2 where field data exist, and use S2's predicted avionics temperatures in a temperature-adjusted prediction.

The recommendation is all three: option 1 in the requirement wording, options 2 and 3 as PA plan commitments with PDR as the due date. The finding is entered in the register of Appendix F.

---

## Summary

- Reliability prediction supports comparative decisions (architecture, derating, parts grade, allocation) well and absolute forecasts of mission success poorly.
- Parts-count prediction sums generic rates over a parts list; parts-stress prediction multiplies a base rate by factors for temperature, electrical stress, quality and environment. MIL-HDBK-217F Notice 2 (1995) is the classic source; its models are dated, omit workmanship, design and software faults, and are constant-rate. ECSS's own handbook on data sources is now marked obsolete.
- The Arrhenius temperature factor is very sensitive to the activation energy: at 0.5 eV, running EOSAT-1's avionics at the 60 °C yellow limit would multiply a 750 FIT planning rate (taken at 25 °C) by 7.7, fifteen times its value at the nominal 15 °C, and cut $R(3\,\mathrm{y})$ to 0.643.
- Two predictions of EOSAT-1 from the same repository differ by 0.184 (block RBD 0.830, SpaceCDF heritage chain 0.646); every number at a review needs its method and boundary.
- Equal apportionment of $R(3\,\mathrm{y})\ge0.80$ gives 0.9635 per subsystem and fails EPS and AOCS; ARINC apportionment matches targets to predicted rates and shows that the AOCS holds about half of the system margin.
- The record of small satellites (42.6 % failed or partly failed in 2009–2016, Wilson interval [0.377, 0.476]; CubeSat Kaplan–Meier one-year survival about 0.34) is an order of magnitude worse in unreliability than EOSAT-1's prediction. The causes it reflects (screening, workmanship, design and software errors, too little system test) lie outside handbook models and inside PA's other disciplines.
- Design-review finding D4-DR-03 recommends labelling the reliability requirement as prediction-basis and adding process requirements that address the field gap.

## Problems

**4.1** Compute the 95 % Wilson and Clopper–Pearson intervals for Jacklin's 2000–2008 failure fraction, taking 40 failures in 139 missions. Test whether the rise to 2009–2016 (163 of 383) is significant with a two-proportion $z$ test, and repeat the test with the 160 of 383 that the report's yearly table gives.

**4.2** Show that no constant-rate model can reproduce both a Kaplan–Meier median of 110 days and a one-year survival of 0.34. What median does an exponential matched to the one-year value predict?

**4.3** Allocate $R(3\,\mathrm{y})\ge0.80$ equally among EOSAT-1's six subsystems. Which subsystems miss the equal target, and by how much? Repeat with ARINC apportionment using the predicted values of Table 4.2, and check that the product of your targets is 0.80.

**4.4** The C2O transceiver planning rate is 2000 FIT. Express it as a gamma prior with shape 2, and update it with one failure in 40 unit-years of field experience. Give the posterior mean and 90 % upper bound. What would the posterior mean be with a stronger prior of shape 10 and the same mean?

**4.5** In about 300 words, explain to a project manager why a handbook reliability prediction is still required at PDR, although it is known to overstate CubeSat reliability by an order of magnitude.

**4.6** A team reports that 13 of its 13 CubeSats have worked for at least a year. What lower bound on the one-year reliability does this demonstrate at 90 % and at 60 % confidence, assuming the missions are independent and alike? Comment on whether the result says anything about EOSAT-1.

**4.7** Compute the Arrhenius acceleration factor between 25 °C and 60 °C for activation energies of 0.3, 0.5 and 0.7 eV. If the OBC, EPS control, PDM and transponder blocks all ran at 60 °C, compute EOSAT-1's $R(3\,\mathrm{y})$ for each activation energy. Does any of them keep the 0.80 requirement?

**4.8** The SpaceCDF Tier-2 chain gives EOSAT-1 $R(3\,\mathrm{y})$ = 0.646. Identify the three modelling choices that make it differ from the block RBD's 0.830, and estimate how much of the difference each choice accounts for by removing propulsion first.

### Answers

**4.1** 40/139 = 0.288, Wilson [0.219, 0.368], Clopper–Pearson [0.214, 0.371]; Rise 0.138, $z$ = 2.85, $p$ = 0.0043 (Fisher exact 0.0045): significant at the 1 % level. With 160 of 383 the rise is 0.130, $z$ = 2.70, $p$ = 0.0069, still significant at 1 %.

**4.2** The exponential through the median gives $R(365)$ = 0.100, not 0.34; one through $R(365)$ = 0.34 has $\lambda=-\ln0.34/365$ per day and a median of $365\ln2/(-\ln0.34)$ = 235 days, not 110.

**4.3** Equal target 0.9635: EPS (0.9494) misses by 0.0141, AOCS (0.9246) by 0.0389. ARINC targets as in Table 4.2; product 0.8000.

**4.4** Posterior mean 2221 FIT; 90 % upper bound 3941 FIT. With shape 10 ($b_0=5\times10^6$ h), the posterior mean is $11/(5\times10^6+350\,640)$ per hour = 2056 FIT.

**4.5** Open answer. A good answer distinguishes comparative from absolute use and names the decisions the prediction supports.

**4.6** $0.10^{1/13}$ = 0.838 at 90 %; $0.40^{1/13}$ = 0.932 at 60 %. The bound applies to that team's population of missions; it transfers to EOSAT-1 only if the designs, processes and environments are shown to be alike.

**4.7** AF = 3.410, 7.725, 17.502. $R(3\,\mathrm{y})$ = 0.7724, 0.6433 and 0.3567; none meets 0.80, so in this model the avionics temperature decides compliance whatever the activation energy.

**4.8** Subsystem-level rates against block-level rates; no credit for redundancy; propulsion in the chain. Removing propulsion raises 0.646 to 0.718; the rest of the difference (0.112) comes from rates and redundancy, which Problem 3.5's single-string comparison (0.629 with block rates and no spares) helps to separate.

## References

- [ECSS-L2-Q30-2023] ECSS, *ECSS Standardization Level 2 — Q30 Dependability* (training slides), September 2023.
- [ECSS-Q-HB-30-08A] ECSS, *Space product assurance — Components reliability data sources and their use*, ECSS-Q-HB-30-08A, 14 January 2011.
- [ECSS-Q-ST-20-10C] ECSS, *Space product assurance — Off-the-shelf items utilization in space systems*, ECSS-Q-ST-20-10C, 8 October 2010.
- [ECSS-Q-ST-30C-R1] ECSS, *Space product assurance — Dependability*, ECSS-Q-ST-30C Rev.1, 15 February 2017.
- [JACKLIN-2019] Jacklin, S. A., *Small-Satellite Mission Failure Rates*, NASA/TM-2018-220034, NASA Ames Research Center, March 2019.
- [KAMINSKIY-GSFC-2015] Kaminskiy, M., *CubeSat Data Analysis*, NASA GSFC Code 371, November 2015.
- [LANGER-BOUWMEESTER-2016] Langer, M. and Bouwmeester, J., "Reliability of CubeSats — Statistical Data, Developers' Beliefs and the Way Forward", SSC16-X-2, 30th AIAA/USU Conference on Small Satellites, 2016.
- [MIL-HDBK-217F-N2] US Department of Defense, *Military Handbook: Reliability Prediction of Electronic Equipment*, MIL-HDBK-217F, December 1991, Notice 2, 28 February 1995. Distribution Statement A.
- [NASA-TM-2014-218261] NASA Engineering and Safety Center, *COTS Components in Spacecraft Systems: Understanding the Risk*, NASA/TM-2014-218261.
- [SSRI-KB] NASA Small Spacecraft Systems Virtual Institute, *Small Satellite Reliability Initiative Knowledge Base*.
- [SWARTWOUT-2013] Swartwout, M., "The First One Hundred CubeSats: A Statistical Look", *Journal of Small Satellites* 2(2), 213–233, 2013.
- [VILLELA-2019] Villela, T. et al., "Towards the Thousandth CubeSat: A Statistical Overview", *International Journal of Aerospace Engineering* 2019, 5063145.
