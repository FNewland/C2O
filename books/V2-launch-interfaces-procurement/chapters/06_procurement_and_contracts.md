# Chapter 6 — Procurement and Contracts

> **Recommended background.** Chapter 1 (routes to orbit) and Chapter 5 (the ICD and the deliverables timeline). *Concurrent Spacecraft Design* (D1), the chapter on cost, schedule and reviews (launch as a WBS element). Reading the SpaceX *Rideshare Payload User's Guide* §9 alongside this chapter helps.

A launch is the largest single purchase most CubeSat projects make, and the one with the least room to negotiate. The price is close to fixed, the date belongs to someone else, and the terms are written by a launch provider who flies dozens of customers and cannot rewrite its contract for each. What the customer controls is the route by which it buys, the timing of the purchase, the readiness of its spacecraft on the date it promised, and the way it carries the risks the contract leaves with it. This chapter covers those four things.

It starts with the routes: buying directly from a launch provider, buying through an integrator or broker, and receiving a launch through a sponsored programme. It then works through the clauses of a launch service agreement and who carries each risk, the schedule from contract to launch, the cost of launch and its uncertainty, and the special position of a university team. The worked example builds EOSAT-1's procurement plan: a cash-flow schedule for an assumed 6UXL slot price and a Monte Carlo estimate of when EOSAT-1 actually flies, given the chance that the spacecraft is late and the launcher slips. It finds that a plan to have the spacecraft ready four months before launch gives only about a two-in-three chance of meeting the delivery date, and recommends six.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe how a CubeSat obtains a launch through a direct contract, an integrator or broker, and a sponsored programme (the NASA CubeSat Launch Initiative, ESA's Fly Your Satellite! and the Canadian CubeSat Project), and state who carries which risk in each
2. List the clauses of a launch service agreement (scope, milestones and payments, delays, termination and rebooking, liability waivers and insurance, export and licensing) and identify the party that carries each risk
3. Build a launch cost estimate and milestone payment schedule, and state which inputs come from published sources and which are assumptions
4. Estimate the probability that a spacecraft meets its launch with a simple Monte Carlo model of readiness and launch slip, and use it to set a readiness date
5. Plan a launch procurement on a university timeline, including the decisions that must be taken before money is committed

---

## 6.1 Ways to buy a launch

### 6.1.1 The three routes

A CubeSat reaches a launcher by one of the following commercial arrangements (Figure 6.1).

**Direct contract with the launch provider.** The customer signs a launch service agreement with the operator of the launcher. Rideshare programmes on large launchers sell this way: the SpaceX rideshare guide states that its services are available through a direct contract or through managed procurement services [SXRPUG]. A direct customer buys a port or a plate position and must bring its own dispenser, or buy one, and do the integration work the integrator would otherwise do. For a single 6U this is rarely sensible; the minimum unit a large launcher sells is a port or plate sized for tens of kilograms.

**Through an integrator or broker.** The integrator buys capacity from the launch provider, fills it with several customers' spacecraft in its own dispensers, and sells each customer a slot with mission management included. The NASA small-spacecraft state-of-the-art report describes this layer of brokers and integrators as the usual way small spacecraft reach orbit, and lists the dispensers they operate [SOA26]. The broker model has been part of CubeSat launch procurement since the early rideshare missions, with lead times measured in months to years [ANDREWS11]. EOSAT-1's reference route is of this type: an EXOpod Nova 6UXL slot on a Transporter-class rideshare [EXTENSION X1].

**Through a sponsored programme.** A government agency buys the launch, integrates the spacecraft and pays for it, and the customer competes for the place. NASA's CubeSat Launch Initiative (CSLI), which flies its CubeSats as Educational Launch of Nanosatellites (ELaNa) missions, is the longest-running example [CSLI; SKROBOT11]; ESA's Fly Your Satellite! programme runs cycles that take university teams through verification to launch [FYS26]; the Canadian Space Agency's Canadian CubeSat Project gave Canadian university teams a route to launch [CSACCP].

![Figure 6.1](figures/out/fig_v2_06_1_procurement_routes.png)

**Figure 6.1** — Procurement routes and the main risks each leaves with the customer. In every route the customer keeps spacecraft readiness and compliance with the ICD; what moves between the routes is the dispenser, integration, price and the contract with the launch provider.

### 6.1.2 What each route moves

The difference between the routes is the list of tasks and risks the customer hands over. In a direct contract the customer holds integration, dispenser procurement and the manifest risk on its own slot. With an integrator, the dispenser, launch-site support and re-manifesting onto another flight move to the integrator, and the customer keeps readiness, compliance and its licences. In a sponsored programme the sponsor also holds the price and the launch contract, and the customer accepts the sponsor's schedule and review process in return.

No route moves spacecraft readiness. A late spacecraft is the customer's problem in all three, and the contract tells the customer what it costs.

### 6.1.3 Secondary payload or rideshare customer

Early CubeSats flew as secondary payloads on missions whose primary customer set the date, the orbit and the go/no-go. Their launch depended on the primary's schedule, and a primary that slipped or failed took the CubeSats with it [PUIG11]. The first ELaNa mission was lost in this way, in the launch failure of its primary mission, which the CSLI programme managers have used as an example of programme risk a CubeSat team cannot control [SKROBOT11].

Dedicated rideshare flights changed the balance. On a flight where every passenger is a rideshare customer, the launch provider's schedule is driven by the manifest as a whole, and the deployment orbit is chosen for the majority. A single CubeSat still has no say over the date, but it is no longer subordinate to one primary. The Spaceflight SHERPA mission, which deployed a record number of satellites from one launch, shows the integration effort this kind of flight demands of the integrator, and the no-harm procedures that protect each passenger from the others [HADALLER16].

---

## 6.2 Sponsored launch programmes

### 6.2.1 NASA CubeSat Launch Initiative and ELaNa

CSLI selects CubeSats from US educational institutions, non-profit organisations and NASA centres through an announcement of partnership opportunity (AoPO), and manifests the selected spacecraft on launches as auxiliary payloads [CSLI]. The programme reports more than 150 CubeSats launched [CSLI]. Selection does not guarantee a launch date; the selected team waits for a manifest assignment, then works with a mission integrator who runs a mission readiness review before delivery [CS101].

CubeSat 101, the programme's guide for first-time developers, describes the full process: the AoPO and proposal, selection, manifesting, the integration and review flow, the documents for flight certification, licensing timelines and the delivery of the spacecraft between four weeks and six months before launch depending on the launcher [CS101]. Its value to a non-US reader is less the eligibility than the realism of its time lines, which come from a programme that has watched many first-time teams through the process.

The New Mexico State University team's account of its first CubeSat, flown through ELaNa 20, records six years from start to launch and is candid about where the time went [RANKIN19]. It is a useful outside view against which to check any university team's plan.

*[Source: [CSLI]; [CS101]; [SKROBOT11]; [RANKIN19]]*

### 6.2.2 ESA Fly Your Satellite!

Fly Your Satellite! takes university CubeSat teams from ESA member and associated states through a staged programme of design reviews, testing at ESA facilities with ESA mentoring, and a launch opportunity. ESA Education reported teams from the third and fourth cycles meeting in Munich in April 2026, and EIRSAT-1, Ireland's first satellite, flew under the second cycle [FYS26]. The programme's distinctive feature for the procurement discussion is that the launch arrives as the reward for passing verification gates with ESA experts in the room, so the team's verification plan and its launch procurement are the same plan.

### 6.2.3 Canadian CubeSat Project

The Canadian Space Agency's Canadian CubeSat Project funded university teams across Canada to build CubeSats and gave them a route to launch [CSACCP]. This chapter draws no launch details from it; it is included because EOSAT-1 is treated as a Canadian-licensed spacecraft (extension X10), and a Canadian team should look first at whatever sponsored programme is open when it starts.

### 6.2.4 The price of a free launch

A sponsored launch removes the largest cash outflow from the budget and replaces it with obligations: the sponsor's reviews, its documentation, its schedule and, in some programmes, its eligibility rules for the team and the mission. The schedule is the obligation that bites. A team selected through an AoPO may wait one to three years for a manifest and then has a fixed delivery date that it must meet or lose. A commercial route with a credit card can sometimes buy a slot nine to twelve months ahead. Problem 6.2 compares the two for a 3U.

---

## 6.3 The launch service agreement

A launch service agreement (LSA) is the contract between the customer and whoever sells it the launch. The rideshare guide is an applicable document to the SpaceX rideshare LSA, and states that deviations from the guide are strongly discouraged and reviewed case by case [SXRPUG]. An integrator's agreement with a CubeSat customer has the same structure at smaller scale, with the integrator's own user manual as the applicable document [EXONOVA]. The commercial terms (price, payment, delay and termination) are not published in the open user's guides; what follows describes the clauses and the allocation of risk, and uses labelled assumptions for the numbers.

### 6.3.1 Scope and the interface baseline

The scope clause says what the provider delivers (a launch to a defined orbit range in a defined period, with a defined dispenser and services) and what the customer delivers (a compliant spacecraft on a defined date with defined documents). The interface baseline is the user's guide plus the ICD; the guide requires the customer to review and sign the ICD to confirm that its content is correct [SXRPUG]. Anything the customer wants beyond the standard service (a non-standard adapter, extra deployment signals) is an optional service at extra cost [SXRPUG].

A team should read the scope clause for three things: the orbit range that counts as delivery (a sun-synchronous rideshare may deliver anywhere within a band of altitudes and local times, and the customer's orbit selection is a deliverable, at L-5 months on the SpaceX flow [SXRPUG]); the launch period, which is a window rather than a date; and the conditions under which the provider may move the customer to another flight.

### 6.3.2 Milestones, payments and delays

Payments follow milestones. A typical structure takes a deposit at signature and further instalments at mission integration kick-off, at the range-safety or final-data milestones, at shipment and at launch. The exact fractions are commercial and vary; this chapter's worked example uses an assumed set (§6.7) to show how the cash flow behaves.

Delay clauses separate who caused the delay. The rideshare guide is explicit on the principle. A material failure by the customer to meet its responsibilities, including non-compliance with the ICD, may cause a customer delay that requires rebooking onto a later flight, with applicable fees; a material failure by the provider may move the launch period or date without rebooking fees to the customer [SXRPUG]. The provider advises the launch date about 60 days before the launch period and sets dates at its discretion [SXRPUG]. A customer therefore carries the cost of its own lateness, and the provider carries only the inconvenience of its own, which the customer still experiences as a later launch.

### 6.3.3 Cross-waivers of liability and insurance clauses

Launch contracts contain reciprocal waivers in which each party agrees to bear its own losses and not to claim against the others involved in the launch. For launches licensed in the United States, signed cross-waivers are required by federal law, and the rideshare guide warns that a late submission may require rebooking [SXRPUG]. The guide also asks the customer for insurance details, additional insureds for third-party liability (TPL) and subrogation waivers as part of launch campaign planning [SXRPUG].

These clauses rest on the international liability regime, in which a launching State is absolutely liable for damage its space objects cause on the surface of the Earth and liable for fault in space [LIAB]. Chapter 14 explains the legal background, the kinds of insurance (pre-launch, launch, in-orbit and third-party liability) and what a university team actually needs. For procurement the point is practical: the waiver and insurance documents are deliverables with dates, and missing them can cost the launch.

### 6.3.4 Re-flight, termination and manifest changes

Three events end or change a booking. **Rebooking** moves the customer to a later flight, usually because the customer was late or non-compliant, for a fee. **Termination** ends the contract; the rideshare guide gives the provider the option to terminate and return the amounts paid, without interest, where the customer's licensing problem would delay the provider's own licence [SXRPUG], and a similar option appears where an export licence cannot be obtained [SXRPUG]. **Re-flight** after a launch failure is a commercial term of some agreements and not others; where it is absent, the customer's protection against launch failure is launch insurance, if it bought any.

Table 6.1 summarises the allocation of risk in a typical integrator agreement.

**Table 6.1** — Risk allocation in a CubeSat launch through an integrator (typical; the governing document is the signed agreement).

| Risk | Carried by | Mechanism | EOSAT-1 exposure |
|---|---|---|---|
| Spacecraft not ready on delivery date | Customer | Rebooking fee; loss of slot | Main programmatic risk (§6.7) |
| ICD non-compliance found late | Customer | Rebooking; waiver if accepted | First RF timing (H4c); mass vs CDS (H1b) |
| Launch vehicle slip | Customer (time), provider (cost) | Date moves without fee | Battery storage drain (Ch 8, Ch 12) |
| Launch failure | Customer, unless insured or re-flight offered | Insurance; re-flight clause | Loss of spacecraft |
| Licence or export permit refused or late | Customer | Rebooking or termination with refund, no interest | ISED, RSSSA licences (Ch 14) |
| Damage to other payloads or launcher | Each party bears own loss | Cross-waivers; TPL insurance | Hazard controls (Ch 7) |
| Dispenser malfunction | Integrator | Integrator's agreement terms | Deployment failure |

*[Source: [SXRPUG] §1.1, §9.2, §9.5, §9.6, Table G-3; [LIAB]]*

---

## 6.4 Schedule: from contract to launch

### 6.4.1 The provider's clock

The launch provider measures everything from the launch date, and its deliverables table fixes the customer's milestones in months before launch: range-safety submissions at L-6 and L-2 months, orbit selection at L-5 months, the licensing certification letter and the ground operations plan at L-2 months [SXRPUG]. The integrator adds its own fit check and acceptance before its dispensers are closed and handed to the launch provider. For EOSAT-1 the campaign extension places shipment to the integrator at L-60 days and close-out between L-45 and L-30 days [EXTENSION X7]. The launch site accepts the payload and its support equipment no more than eight weeks before launch unless asked otherwise [SXRPUG].

The contract itself must be signed early enough for the first deliverables. Mission integration analysis inputs (CAD, mass properties, pin-out, test approach) are needed for the provider's analysis cycle that ends at the launch campaign readiness review [SXRPUG]. A signature at about L-15 months, the assumption used in Chapter 5, leaves time for those inputs at about L-8 months. Integrators sell slots closer to launch when capacity remains, but a team that signs at L-9 months has to deliver most of Chapter 5's documents almost at once.

### 6.4.2 The team's clock

The spacecraft team measures from its own start and from its reviews. The two clocks meet at one date that matters more than any other: the date the spacecraft must leave for the integrator, fully tested, with its documents. Everything the team does must be planned backwards from that date, and the launch date is only the anchor of the provider's clock.

The difficulty is that the team's estimate of when its spacecraft will be ready is the least reliable number in the project. Cost-estimating practice calls the problem optimism bias: estimates made from the inside view (the plan of the current project) are systematically earlier and cheaper than the outturn of similar projects, and reference-class forecasting corrects them by looking at what happened to comparable projects. For CubeSats the reference class is well documented in the SmallSat Conference literature. RANKIN19's six years is one data point; CubeSat 101 builds generous margins into its CSLI time lines for the same reason [CS101].

### 6.4.3 What a slip costs

A launch slip costs the team in several ways. The team stays together longer than planned, which for a university team means students graduating and paid staff being paid. The spacecraft sits charged in storage or in a closed dispenser, which costs battery state of charge (Chapter 8) and may force a recharge decision (Chapter 12). And a rebooking, if the slip is the customer's, costs a fee and a later slot on a flight whose orbit may differ.

---

## 6.5 Cost of launch and its uncertainty

### 6.5.1 What the open sources give

Launch prices for small payloads are rarely published in a form a student can cite. The NASA state-of-the-art report gives one published reference point for rideshare on the SpaceX Transporter missions: prices from about US$350k for about 50 kg [SOA26]. That point is for a 50 kg allocation on a port, and it implies

$$p_{kg}=\frac{350\ 000\ \mathrm{USD}}{50\ \mathrm{kg}}=7000\ \mathrm{USD/kg}$$

It is not the price of a CubeSat slot. A CubeSat in a dispenser pays for a share of the port, the dispenser, the integrator's engineering and launch-site work, and the integrator's margin, and the customer cannot buy a fraction of a port at the port's price per kilogram.

### 6.5.2 Pro-rata value and slot price

The pro-rata value of EOSAT-1's mass at the published rate is

$$C_{pro}=p_{kg}\,m=7000\times 12.378=86\ 646\ \mathrm{USD}$$

and of the full 6UXL allowance, 16.0 kg, it is 112 000 USD. These are floors for the launch element alone. For the procurement plan this chapter assumes a 6UXL slot price, including the integrator's services, distributed triangularly between 200k, 300k and 400k USD with a mean of 300 000 USD [ASSUMPTION A6-1: no open source gives a CubeSat slot price; replace with a quotation]. The central value is 3.5 times the pro-rata value of EOSAT-1's mass, a ratio that reflects the dispenser and services and that a team should test against real quotations.

### 6.5.3 Cost uncertainty and contingency

The launch price is fixed once signed, so the uncertainty in launch cost lies in the extras: rebooking fees, a longer campaign, travel, shipping as dangerous goods, insurance, and additional tests the integrator asks for. Good practice holds two reserves: a contingency sized from the risk register (the sum of probability times cost impact over identified risks) and a management reserve for risks not yet identified, commonly 10–25 % of the base estimate depending on novelty. A team that budgets the launch price and nothing else has planned for the case in which nothing goes wrong.

The risk-exposure arithmetic is simple. If a six-month slip has probability $p=0.3$ and costs a standing team of 15k USD a month plus a 10 % rebooking fee on a 300k USD price, the impact is

$$I=6\times 15\ 000+0.10\times 300\ 000=120\ 000\ \mathrm{USD}$$

and the exposure carried in the contingency is $pI=36\ 000$ USD. These inputs are illustrative (Problem 6.1); the method is what a team needs.

---

## 6.6 Procurement for a university team

### 6.6.1 Before committing money

A university team faces constraints a company does not: a fiscal year that may not match the payment schedule, procurement rules that require competitive quotations or approval above a threshold, a legal office that must review a contract written under another country's law, and an export-control office that must review what the team ships abroad. Each of these takes weeks to months, and all of them must be complete before signature.

A practical order of work is:

1. Decide the route (sponsored or commercial) and the orbit and date the mission needs, with the margins of Chapter 1.
2. Issue a request for information (RFI) to two or three integrators with the spacecraft's mass, envelope, hazards (battery, pressure vessel, propellant, transmitters) and the wanted orbit and period.
3. Compare the answers on price, dispenser fit, the integrator's deliverables and their dates, and the terms for rebooking and termination.
4. Take the draft agreement through the university's legal, procurement and export-control offices, with the funding source confirmed for each payment milestone.
5. Sign only when the spacecraft schedule, planned backwards from the delivery date with an outside-view margin, supports the slot.

### 6.6.2 The RFI

An RFI is the first conversation in writing. It should state what the team knows and ask the integrator to state what it requires. Useful questions include the dispenser and slot class offered for the spacecraft's mass and length; the mass, CG and protrusion limits of that slot; the switch, RBF and access-window configuration; the ejection velocity and tip-off envelope; the integrator's deliverables and their L-x dates; the treatment of pressure vessels and propellants on the flight; the transmitter turn-on rule on the flight; the payment schedule and the rebooking and termination terms; and the cost of options such as a second fit check.

### 6.6.3 Risk register lines

Launch procurement adds a handful of lines to the project risk register that a university team should carry from the day it chooses a route: spacecraft late for delivery; launch vehicle slip beyond the battery's storage limit; licence or export permit late; a late ICD change forcing rebooking; launch failure; and integrator business failure. Each needs an owner, a likelihood, an impact and a planned response.

### 6.6.4 Buying flight units from a catalogue

Most of a CubeSat is bought, and the purchase of its units meets the launch schedule at three points: what "compatible" means on an order, what the seller needs before it may export, and how long delivery takes.

**Option sheets.** Catalogue units are sold by option sheet. The buyer selects the supply and bus pins, the bus addresses, the connector heights, the terminations and the grounding of the mounting holes on a form that becomes part of the order. Two units advertised for the same stack are compatible only when their option sheets agree, and one seller cannot check its unit against another seller's. The agreed option sheets are therefore interface documents. They go under configuration control with the ICD of Chapter 5, and each delivered unit is checked against its sheet at incoming inspection (V1 Chapter 8, §8.1.3).

**What the seller asks before it ships.** Many suppliers of CubeSat units are in the European Union, and a seller there exports under the Union's dual-use regulation, whose Annex I lists, among other things, star trackers of 20 arc seconds or better, certain satellite-navigation receivers, and spacecraft, spacecraft buses and some of their on-board systems [EU2021-821]. The Union has a general export authorisation that names Canada among its destinations; which listed items it leaves out was not read for this edition. Whether a given unit is listed, and whether an authorisation covers it, is the seller's determination to make and the seller's licence to obtain. The buyer's part is paperwork and time. One Dutch seller's published terms make an End User Statement and a Mission Statement mandatory for an order, require the buyer to supply the documents a licence needs, warn that some items may not be available in the buyer's country, and treat a refused licence as force majeure [CSS-TERMS]. A team should expect to be asked who the end user is, what the mission is, where the unit will be integrated and launched, and for an undertaking about re-export.

The re-export undertaking matters at the launch interface. Shipping the finished spacecraft to an integrator and a launch site in other countries moves every bought unit across those borders (Chapter 12, §12.2.3), and a statement that named only the university's laboratory may not cover that. The statement should name the integrator's country and the launch country from the start, and where they are not yet known it should say so and say how the seller will be told.

The contract terms follow from this. A force majeure clause for a refused licence leaves the schedule risk of the seller's export process with the buyer. The order should state who applies for which licence and by when, and what happens to the deposit if a licence is refused or is still pending on a stated date.

**Lead time.** Delivery time is a schedule line of the same kind as the launch milestones of §6.4. Catalogue pages read for this edition quoted 4 to 6 weeks for a structure and 16 weeks for an electric thruster; the pages were stored copies of unknown date, so the figures show the spread and are not quotations [CSS-CAT]. A unit ordered with options away from the default, or one that needs an export licence, takes longer than its catalogue figure, and the licence time is not the seller's to promise. The project schedule carries each long-lead unit as a line with its order date, its quoted lead time, its licence status and a delivery date that the spacecraft-ready milestone can be checked against (V2-DR-07). The line also records the state of the unit's interface data: where the interface document is released only under a non-disclosure agreement signed after the order, the design cannot use it until then, and that wait belongs in the schedule.

The rules themselves are L1's subject (L1 Chapter 8, §8.6.1), and the notice in the front matter of this book applies to everything in this section. The seller, the Canadian export authority and the university's export office are the ones who confirm what a particular purchase needs.

*[Source: Regulation (EU) 2021/821 Annex I, read from a consolidated copy of November 2025, and the European Commission's dual-use export page; CubeSatShop and ISISPACE general terms and conditions; CubeSatShop catalogue pages (stored copies); all read for the GenCube research of December 2026 and to be checked against the current texts]*

---

## 6.7 Worked example: EOSAT-1 launch procurement plan

### 6.7.1 Inputs

- Route: integrator slot, EXOpod Nova 6UXL, SSO Transporter-class rideshare [EXTENSION X1].
- Mass: 12.378 kg wet (`prop.yaml`, H1a); slot allowance 16.0 kg [EXONOVA].
- Published price point: from about US$350k for about 50 kg [SOA26].
- Slot price: triangular 200k / 300k / 400k USD [ASSUMPTION A6-1].
- Milestones: signature L-15 months and kick-off L-12 months [ASSUMPTION, Chapter 5]; range-safety submission L-6 months and licensing letter L-2 months [SXRPUG Table G-3]; shipment L-60 days [EXTENSION X7].
- Payment fractions: 10 % at signature, 20 % at kick-off and ICD issue 1, 30 % at the L-6 month range-safety submission, 30 % at the L-2 month licensing letter and shipment, 10 % at launch [ASSUMPTION A6-2].
- Spacecraft readiness: planned ready at L-4 months; 35 % chance of being on time, otherwise late by a lognormal amount with median 2.0 months and logarithmic standard deviation 0.8 [ASSUMPTION A6-3: an outside-view allowance for a first-time university team, cf. RANKIN19].
- Rideshare cadence: one flight every 4 months; a missed delivery rebooks to the first later flight the spacecraft can meet [ASSUMPTION A6-4].
- Launcher slip of the booked flight: 50 % no slip, otherwise exponential with mean 1.5 months [ASSUMPTION A6-5].

### 6.7.2 Method

The script `analysis/ch06_procurement.py` computes the payment schedule from the fractions and the central price, and runs a Monte Carlo of 200 000 trials of the launch delay. Each trial draws the spacecraft's lateness $\ell$ and the launcher slip $s$. The spacecraft meets its delivery if $\ell\le m$, where $m$ is the margin between the planned readiness date and the shipment date:

$$m=4.0-\frac{60}{30.44}=2.03\ \mathrm{months}$$

If it misses, it is rebooked $k=\lceil(\ell-m)/4\rceil$ flights later, and the delay to launch from the originally booked date is

$$D=4k+s$$

The probability of meeting delivery has a closed form against which the Monte Carlo is checked:

$$P(\ell\le m)=0.35+0.65\,\Phi\left(\frac{\ln m-\ln 2.0}{0.8}\right)$$

where $\Phi$ is the standard normal cumulative distribution.

### 6.7.3 Results: cash flow

Table 6.2 gives the payment schedule at the central slot price.

**Table 6.2** — EOSAT-1 launch payment schedule at the central assumed price of 300k USD.

| Milestone | L-x (months) | Payment (USD) | Cumulative (USD) |
|---|---|---|---|
| Signature of launch service agreement | −15 | 30 000 | 30 000 |
| Mission integration kick-off / ICD issue 1 | −12 | 60 000 | 90 000 |
| Range-safety submission (L-6 M) | −6 | 90 000 | 180 000 |
| Licensing certificate and shipment (L-2 M) | −2 | 90 000 | 270 000 |
| Launch | 0 | 30 000 | 300 000 |

*[Source: `analysis/ch06_procurement.py`; ASSUMPTIONS A6-1, A6-2; milestones from [SXRPUG] Table G-3 and X7]*

Figure 6.2 plots the payments and the cumulative amount paid at the central slot price.

![Figure 6.2](figures/out/fig_v2_06_2_payments.png)

**Figure 6.2** — EOSAT-1 launch milestone payments and cumulative amount paid, at the central assumed slot price. Data: `analysis/ch06_procurement.py`.

By the time EOSAT-1 must ship, 180 000 USD (60 % of the price) has been paid. That is the money at risk if the team misses its delivery and the agreement treats the miss as a customer delay. A team whose funding arrives in annual instalments should line up the L-6 month payment with the fiscal year in which it falls; on a launch at the end of a fiscal year, the L-6 and L-2 month payments land in the same year.

### 6.7.4 Results: schedule risk

The Monte Carlo gives a probability of 0.679 that the spacecraft meets its delivery with readiness planned at L-4 months; the closed form gives 0.68. One trial in three is rebooked (0.321). The delay to launch from the booked date has a median of 0.9 months, a mean of 2.34 months, an 80th percentile of 4.1 months and a 95th percentile of 8.0 months (Figure 6.3).

![Figure 6.3](figures/out/fig_v2_06_3_slip_cdf.png)

**Figure 6.3** — Cumulative distribution of EOSAT-1's launch delay from the booked date, for readiness planned at L-4 months and at L-6 months. Model: spacecraft lateness, rebooking on a four-month cadence and launcher slip, all assumed (A6-3 to A6-5). Data: `analysis/ch06_procurement.py`.

Moving the planned readiness date to L-6 months, with the same lateness distribution, raises the probability of meeting delivery to 0.876 and lowers the 80th-percentile delay from 4.1 to 2.6 months. The remaining delay is mostly the launcher's own slip, which the customer cannot buy down.

### 6.7.5 Sanity checks

- **Closed form against Monte Carlo.** 0.68 analytic against 0.679 sampled, a difference within the sampling error of 200 000 trials (standard error about 0.001).
- **Limiting case.** The probability that the launch happens on the booked date is the product of meeting delivery and the launcher not slipping, $0.679\times 0.5=0.34$; the Monte Carlo gives 0.341. With no spacecraft lateness the model would reduce to the launcher slip alone, a 50 % chance of no delay.
- **Price against the published point.** The central slot price is 3.5 times the pro-rata value of the mass at the SOA26 rate, which is plausible for a dispenser slot with services and is flagged as the input most in need of a quotation.

### 6.7.6 Design-review finding V2-DR-07: readiness date

With the assumptions stated, a plan to complete EOSAT-1 at L-4 months leaves about a one-in-three chance of missing the delivery date and paying a rebooking, with 180 000 USD already paid. The options are:

1. Plan readiness at L-6 months (probability of meeting delivery 0.876 on the same assumptions), accepting a longer storage period for a spacecraft that is on time (Chapter 8 and Chapter 12 treat the battery consequences).
2. Sign later, for a flight whose L-60 day date matches a credible readiness date, accepting the risk that no slot is available.
3. Negotiate a rebooking clause with a reduced fee for a first rebooking, in exchange for an earlier payment.

The recommendation for EOSAT-1 is option 1, with the L-6 month readiness date written into the project plan and the TBD closures of Chapter 5 scheduled to meet it. The finding is programmatic and depends on assumptions A6-3 to A6-5; it should be recomputed with the team's own schedule history once it has one.

---

## Summary

Table 6.3 collects the chapter's main points.

**Table 6.3** — Chapter 6 in summary.

| Topic | Main points |
|---|---|
| Routes | Direct contract, integrator or broker, sponsored programme; the route moves dispenser, integration and price risk, never spacecraft readiness |
| Sponsored programmes | CSLI/ELaNa (more than 150 CubeSats), ESA Fly Your Satellite!, CSA Canadian CubeSat Project; free launch in exchange for the sponsor's schedule and reviews |
| Launch service agreement | User's guide is an applicable document; customer delay leads to rebooking with fees, provider delay moves the date without fees; cross-waivers and insurance details are dated deliverables; termination with refund without interest where licences fail |
| Schedule | Plan backwards from the shipment date (L-60 days for EOSAT-1); range-safety deliverables at L-6 months; correct the inside view with a reference class |
| Cost | Published point about US$350k for about 50 kg (7000 USD/kg); EOSAT-1 pro-rata 86 600 USD; slot price an assumption (central 300k USD); hold contingency and management reserve |
| Bought units | Sold by option sheet, which becomes an interface document; EU sellers ask for end-user and mission statements and may treat a refused export licence as force majeure; lead time, licence status and interface-data status carried as schedule lines |
| EOSAT-1 | 60 % of the price paid by shipment; readiness at L-4 months gives P(meet delivery) 0.679 and P80 delay 4.1 months; at L-6 months 0.876 and 2.6 months; finding V2-DR-07 |

---

## Problems

**6.1** **Risk register.** A university team estimates a 30 % chance that its spacecraft will be six months late. Its standing costs are 15 000 USD a month, and a customer-caused rebooking costs 10 % of a 300 000 USD price. (a) Compute the impact and the risk exposure. (b) Write the register line with owner, trigger, response and residual risk. (c) What single schedule decision would most reduce the exposure?

**6.2** **Sponsored or commercial for a 3U.** A 4.0 kg 3U team can apply to a sponsored programme whose next AoPO opens in three months, or buy a commercial slot. (a) Compute the pro-rata value of the 3U at the SOA26 rate. (b) Using the time line of Problem 5, give the earliest and latest launch the sponsored route offers from today. (c) List two non-financial reasons to prefer each route.

**6.3** **Cash flow with a large deposit.** An integrator offers a lower price if the customer pays 50 % at signature, 25 % at L-6 months and 25 % at L-2 months, on a 300 000 USD price. (a) Give the three payments. (b) How much is paid by the L-6 month milestone, and how does that compare with Table 6.2? (c) What does the customer give up in exchange for the lower price?

**6.4** **RFI.** Draft five questions for an integrator's RFI for EOSAT-1, each tied to a line of Table 5.3 or a risk of Table 6.1.

**6.5** **A sponsored-programme time line.** Suppose an AoPO is open for 3 months, selection follows 5 months after proposals close, the selected spacecraft is manifested on a launch 12 to 36 months after selection, and delivery is 1 to 6 months before launch. (a) Give the earliest and latest launch, in months from the AoPO opening. (b) Give the earliest and latest delivery date. (c) What does the spread mean for a team whose students are in the second year of a four-year degree?

**6.6** **Price per kilogram.** At the SOA26 rate, compute the pro-rata launch value of a 4.0 kg 3U and a 24.0 kg 12U. Explain why the slot price for the 3U is likely to be a larger multiple of its pro-rata value than the slot price for the 12U.

**6.7** **Launching on the booked date.** Using the EOSAT-1 Monte Carlo assumptions with readiness at L-4 months, what is the probability that EOSAT-1 launches on its originally booked date? Check the Monte Carlo value with a product of probabilities and state the assumption the product needs.

**6.8** **Readiness and battery.** With readiness planned at L-6 months, an on-time EOSAT-1 waits about four months between completion and shipment. Using Chapter 8, explain what this does to the battery plan and which ICD line it affects.

---

### Answers

6.1 (a) Impact 6 × 15 000 + 0.10 × 300 000 = 120 000 USD; exposure 0.3 × 120 000 = 36 000 USD. (b) Open answer. (c) An earlier planned readiness date (§6.7.6).
6.2 (a) 28 000 USD. (b) 23 to 47 months from today (20 to 44 months from the AoPO opening, Problem 5, plus 3 months). (c) Open answer.
6.3 (a) 150 000, 75 000 and 75 000 USD. (b) 225 000 USD by L-6 months, against 180 000 USD in Table 6.2. (c) Cash earlier and exposure to loss of the deposit on termination.
6.4 Open answer.
6.5 (a) 3 + 5 + 12 = 20 months to 3 + 5 + 36 = 44 months. (b) Delivery between 14 months (20 − 6) and 43 months (44 − 1). (c) The launch may fall after the students who built the spacecraft graduate; continuity must be planned.
6.6 28 000 USD and 168 000 USD. Dispenser, integration and services costs are largely per slot, so they weigh more heavily on a small spacecraft.
6.7 0.341 by Monte Carlo; 0.679 × 0.5 = 0.34, assuming spacecraft readiness and launcher slip are independent.
6.8 Open answer: the storage time between final charge and separation sets the final-charge SoC (Chapter 8, X5); the ICD line "SoC at final charge / at separation" and the recharge decision of Chapter 12.

---

## References

Keys refer to `SOURCES.md`.

- [ANDREWS11] Andrews, J. and Bonnema, A., "Ticket To Space — How to Get your Small Satellite from the Cleanroom to Orbit", SmallSat 2011.
- [CS101] NASA CSLI, *CubeSat 101*, October 2017.
- [CSS-CAT] CubeSatShop, product catalogue pages (structures, thrusters), stored copies of unknown date.
- [CSS-TERMS] ISIS – Innovative Solutions In Space B.V., general terms and conditions of CubeSatShop and of ISISPACE.
- [CSACCP] Canadian Space Agency, "Canadian CubeSat Project".
- [CSLI] NASA Kennedy Space Center, "CubeSat Launch Initiative".
- [EU2021-821] Regulation (EU) 2021/821 of the European Parliament and of the Council setting up a Union regime for the control of exports, brokering, technical assistance, transit and transfer of dual-use items, Annex I as amended.
- [EXONOVA] Exolaunch, *EXOpod Nova User Manual*, Rev. 1.2, June 2024.
- [FYS26] ESA Education, "Fly Your Satellite! teams gather in Munich", 30 April 2026.
- [HADALLER16] Hadaller, A. et al., "Spaceflight's FORMOSAT-5/SHERPA Mission", SmallSat 2016.
- [LIAB] UNOOSA, *Convention on International Liability for Damage Caused by Space Objects*, 1971.
- [PUIG11] Puig-Suari, J. et al., "Recent CubeSat Launch Experiences on U.S. Launch Vehicles", SmallSat 2011.
- [RANKIN19] Rankin, K. et al., "How Not to Build a CubeSat", SmallSat 2019.
- [SKROBOT11] Skrobot, G., "ELaNa – Educational Launch of Nanosatellite", SmallSat 2011.
- [SOA26] Weston, S. (ed.), *State-of-the-Art Small Spacecraft Technology*, NASA/TP-20260003140, May 2026, ch. 10.
- [SXRPUG] SpaceX, *Rideshare Payload User's Guide*, Version 11, August 2026.
