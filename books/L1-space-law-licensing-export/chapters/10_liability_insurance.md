# Chapter 10 — Liability and Insurance

> **Recommended background.** Chapter 2 §2.3 (the Liability Convention and the launching State), Chapter 9 (the national regimes, including Transport Canada's launch requirements and the UK's insurance baseline) and Chapter 12 §12.6 (re-entry casualty risk). *Space Sustainability* (L2) owns the re-entry survivability analysis that this chapter's numbers rest on. *Launch Interfaces and Procurement* (V2) covers the launch services agreement as a procurement document.

If a fragment of EOSAT-1 survives re-entry and damages a house in another country, that country does not sue the university. It presents a claim, through diplomatic channels, to Canada and to the United States as the satellite's launching States, and those States are liable without any need to prove fault. Whether the university ever pays depends on what national law and contracts say between the State and the operator. This chapter follows that chain from the treaty to the operator, sets out the indemnities and caps each regime uses, describes the insurance a small-satellite mission may be asked to hold, and then does the arithmetic that sits behind every insurance requirement: the expected loss and the maximum probable loss of a re-entry. The arithmetic shows why insurance figures are millions of euros when the expected loss is a few hundred, and why a casualty expectation below the 1:10 000 criterion still leaves one casualty inside the loss a regulator plans for. The chapter closes with the liability and cross-waiver clauses an engineer should flag in a launch services agreement for the university's counsel.

Every regulatory statement is dated to 1 December 2026. Liability, indemnity and insurance are legal and commercial matters; this chapter equips an engineer to supply the technical inputs and to ask the right questions, and leaves the decisions to counsel and the institution's risk office.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Trace liability for damage caused by a space object from the Liability Convention, through the launching States, to the operator, and identify the national instrument (if any) that closes each link
2. Identify the insurance a small-satellite mission may need (launch third-party liability, in-orbit third-party liability, property), who requires each, and who holds it
3. Compute the casualty expectation of an uncontrolled re-entry from a fragment list, the expected third-party loss, and a maximum-probable-loss bound, and compare them with regime insurance figures
4. Explain reciprocal waivers of claims in a rideshare and list the parties to them
5. Draft the questions on liability, indemnity, waivers and insurance that a university's engineer should put to counsel before a launch services agreement is signed

---

## 10.1 From State liability to operator liability

### 10.1.1 What the treaties fix

Two treaty provisions set the frame. Article VI of the Outer Space Treaty makes each State internationally responsible for national activities in outer space, including those of non-governmental entities, and requires those activities to be authorised and continually supervised by the appropriate State. Article VII makes each State that launches or procures the launch of an object, and each State from whose territory or facility an object is launched, internationally liable for damage it causes [UN-OST].

The Liability Convention turns Article VII into rules [UN-LIAB]:

- a **launching State** is a State that launches or procures the launching of a space object, or from whose territory or facility it is launched (Art. I);
- the launching State is **absolutely liable** for damage caused by its space object on the surface of the Earth or to aircraft in flight (Art. II);
- for damage caused **elsewhere than on the surface**, to another State's space object or to persons or property on board, it is liable only if the damage is due to its fault or the fault of persons for whom it is responsible (Art. III);
- where two States' objects collide and damage a third State, the first two are jointly and severally liable to the third, on the absolute or fault basis according to where the damage occurs (Art. IV);
- where two or more States jointly launch an object, they are jointly and severally liable, and a State that has paid may claim indemnification from the others; they may agree how to apportion liability among themselves (Art. V);
- a claim is presented by the State that suffered the damage, or whose nationals did, through diplomatic channels (Art. VIII), within one year of the damage or of the identification of the liable launching State (Art. X);
- compensation is assessed under international law and the principles of justice and equity (Art. XII).

*[Source: UN-OST Arts VI, VII; UN-LIAB Arts I–V, VIII, X, XII]*

Chapter 2's worked example applied Article I to EOSAT-1. Under the reference arrangement (E-2: a Canadian university procures a rideshare from a US launch site), Canada is a launching State because it procures the launch through its university, and the United States is a launching State because the launch is from its territory. Both are jointly and severally liable for surface damage under Articles II and V. A claimant State may claim the full amount from either.

### 10.1.2 How the chain reaches the operator

The Convention says nothing about operators. Each launching State decides, in its own law and contracts, whether and how it recovers from the private party whose activity caused the claim. Figure 10.1 shows the chain for EOSAT-1, with the links that exist and the one that, on the instruments reviewed for this edition, does not.

![Figure 10.1](figures/out/fig_L1_10_1_liability_chain.png)

**Figure 10.1** — Liability chain for surface damage by EOSAT-1 under the E-2 launch arrangement. The orange box marks the link for which no general Canadian instrument was found; the grey boxes show how the UK closes it and how Bill C-28 would close it for launch and re-entry operators.

*[Source: UN-LIAB; TC-LAUNCH-REQ; US-14CFR440 §§440.9, 440.17; UK-OSA s. 10; UK-SIA ss. 12, 34–36; UK-SIA-IND-25; LOP-C28; figure `figures/scripts/fig_L1_10_1_liability_chain.py`]*

The chain has a launch link, an in-orbit link and a pending one.

**Launch phase.** During the launch, the launch operator's licence carries a financial-responsibility requirement. In the US, the FAA sets the amount of the operator's third-party liability insurance from a maximum probable loss determination, and the policy names as additional insureds the licensee, its customer, their contractors and subcontractors, and the United States (14 CFR §440.9(b)) [US-14CFR440]. In Canada, TC's draft requirements oblige the launch operator to insure third-party liability in an amount set by the Minister, naming the operator's customers and their contractors and the Government of Canada, and to indemnify Canada against Liability Convention and other international-law claims arising from its acts or omissions, to the extent its insurance has not compensated the Government [TC-LAUNCH-REQ]. EOSAT-1, as a customer of a US launch, is an additional insured under the launch operator's Part 440 policy for the launch phase. The Part 440 policy period and scope are set in the licence; a payload customer should read the launch agreement to find where the launch phase ends.

**In-orbit and re-entry phase.** Once deployed, EOSAT-1 is the university's satellite. In the UK, the operator of a satellite licensed under the OSA must indemnify the Government against claims arising from its activities, up to the limit in its licence (OSA s. 10), and the CAA's baseline for a standard orbital mission outside the UK is €60 million of insurance and indemnity [UK-OSA; UK-CAA-INS]. In Canada, the instruments reviewed for this edition (ISED's CPC-2-6-02 and N2 conditions, the RSSSA and its Regulations, and TC's launch requirements) were not found to impose a third-party insurance or indemnity requirement on the operator of a satellite in orbit. That finding is about the instruments as read and summarised in SOURCES.md; it is not a legal opinion that no such obligation exists, and whether Canada could recover from a university under general law, or through a licence condition, is a question for counsel.

**Pending law.** Bill C-28 would let the Minister of Transport require owners and operators of launch and re-entry vehicles to indemnify the Government of Canada for third-party claims, including claims under the Liability Convention, and would let regulations set their financial responsibility (clauses 5, 8, 12) [LOP-C28]. It would not reach a satellite operator in orbit. ISED's consultation paper of October 2026 on a possible Space Act proposes clear authority to impose liability, insurance and indemnification requirements on operators of space missions; it is a consultation with comments due by 21 December 2026, and no bill exists (Chapter 9 §9.1.4) [ISED-SPB-007-26, para. 66].

### 10.1.3 Indemnities and caps compared

Table 10.1 sets out the instruments side by side.

**Table 10.1** — How each regime passes liability from the State to the operator, as of 1 December 2026.

| Regime | Launch phase | In orbit and re-entry | Cap on the operator's liability to the State |
|---|---|---|---|
| Canada (today) | Launch operator insures (amount set by the Minister) and indemnifies Canada (TC draft v0.4) | No general instrument found for satellite operators | Not stated |
| Canada (Bill C-28, not in force) | Minister may require indemnity from launch and re-entry operators; may indemnify them; may set or waive financial responsibility | Not addressed | By regulation, if made |
| United States | Launch operator insures to the FAA's MPL figure, at most the lesser of $500 million or the maximum available at reasonable cost (§440.9(c)); reciprocal waivers (§440.17) | Not addressed by the FCC's §25.122 certifications | Launch: the insured amount per §440.9 |
| United Kingdom, SIA (activities in the UK) | Operator strictly liable for damage in the UK (s. 34); indemnifies the Government (s. 36); launch-phase insurance from the CAA's modelled requirement | Same Act for UK-operated satellites; in-orbit insurance follows the OSA figures | Every operator licence must specify a limit on s. 36 liability (s. 12(2), as amended from 18 February 2026); the Secretary of State indemnifies above the cap (s. 35) |
| United Kingdom, OSA (UK persons abroad) | Procuring a launch abroad: €60 m | Standard mission: €60 m insurance and indemnity; insurance waivable for low-risk missions, indemnity not | Limit set in the licence (s. 10(1A)) |

*[Source: TC-LAUNCH-REQ; LOP-C28; US-14CFR440; US-47CFR25; UK-SIA; UK-SIA-IND-25; UK-OSA; UK-CAA-INS]*

The UK structure is worth understanding because it is the most complete. The operator's exposure to the Government is capped by its licence; claims above the cap fall to the State, which the SIA makes explicit by requiring the Secretary of State to indemnify a claimant for any amount a regulatory cap cuts off. The insurance requirement and the indemnity limit are set at the same figure for a standard OSA mission, so the operator's insurer pays the first €60 million and the State carries the tail. When the CAA waives insurance for a low-risk mission, the operator is left holding the €60 million indemnity uninsured, which a university's risk office would need to accept knowingly.

---

## 10.2 Insurance products for a small-satellite mission

The cover a mission might hold falls into launch liability, in-orbit liability and property. Of these, only launch liability is usually in place for a university CubeSat team, and it is bought by the launch operator.

**Launch third-party liability.** Covers bodily injury and property damage to third parties during the launch. It is bought by the launch operator because its licence requires it (§440.9 in the US; TC's requirement in Canada), and the payload customer is protected as an additional insured. The customer does not normally buy it, but should confirm in the launch agreement that it is named.

**In-orbit third-party liability.** Covers claims arising from the satellite after separation, including collision and re-entry. It is required by the UK for OSA-licensed missions (€60 million baseline) and by no instrument found in Canada or among the FCC's streamlined certifications. A university operator may still choose to buy it, or find that its institutional liability policy excludes space activities and must be extended. Either way, the decision belongs to the institution's risk office, informed by the engineering numbers of §10.3.

**Property (first-party) cover.** Covers loss of the satellite itself, at launch or in orbit. It is a commercial choice for the owner; no regulator requires it. For a university mission whose value lies mostly in student labour and grant-funded hardware, the funder's terms are the usual reason to consider it.

No open, dated source for premium rates or market capacity for small satellites was found for this edition, and the book quotes none. An engineer asked "what will insurance cost?" should answer with the technical inputs an underwriter needs (casualty expectation, collision probability, disposal reliability, mission duration, the launch vehicle's record) and leave the price to a broker.

---

## 10.3 Expected loss and maximum probable loss

### 10.3.1 Casualty expectation of an uncontrolled re-entry

The casualty expectation $E_c$ is the expected number of people injured or killed by fragments that survive re-entry and reach the ground. For a fragment $i$ of cross-sectional area $A_i$, the debris casualty area is the area within which a standing person would be struck, using the 0.36 m² human cross-section of NASA-STD-8719.14 [NASA-STD-8719.14]:

$$
A_{c,i} = \left(0.6 + \sqrt{A_i}\right)^2 ,
$$

with 0.6 m the square root of 0.36 m². A fragment counts only if its impact kinetic energy reaches 15 J. For $N$ counted fragments the total debris casualty area is

$$
A_c = \sum_{i=1}^{N} A_{c,i} ,
$$

and the casualty expectation is

$$
E_c = A_c \, \bar{\rho}_{\mathrm{pop}} ,
$$

where $\bar{\rho}_{\mathrm{pop}}$ is the population density averaged over the ground track for the orbit's inclination. Each term is dimensionally consistent: m² × people/m² gives people. Two limiting checks follow directly: every counted fragment contributes at least 0.36 m², so $A_c \ge 0.36N$; and $E_c$ scales linearly with population density, so a polar orbit, which spends more time over sparsely populated high latitudes, gives a lower $E_c$ than a mid-inclination orbit for the same fragments.

SpaceCDF's `reentry_casualty()` (`design/packages/spacecdf-common/src/spacecdf_common/physics/debris.py`) implements this screening: survival rules by material (steel wheel rotors and cell cans, titanium, glass optics, fasteners), terminal-velocity impact energy against the 15 J threshold, the casualty area above, and an orbit-averaged population density by inclination band (14 people/km² for inclinations above 60°). It is a screening model; a licence application would cite a run of NASA's DAS or ESA's DRAMA (Chapter 12).

### 10.3.2 Expected loss

If each casualty is valued at $V$, the expected third-party loss of the re-entry is

$$
E[L] = E_c \, V ,
$$

ignoring property damage, which for fragments of a few hundred grams is small beside the value placed on injury. The choice of $V$ is not an engineering decision. Governments publish values of a statistical life for regulatory appraisal, and insurers have their own; neither was verified for this edition, so this chapter uses $V$ = €10 million as an illustrative round figure, stated as an assumption and chosen so that the result can be compared directly with the UK's euro-denominated baseline. Every result below scales linearly with $V$.

### 10.3.3 Maximum probable loss

Insurance requirements are not set from the expected loss. The FAA defines the maximum probable loss (MPL) as the greatest loss reasonably expected from a licensed activity, where "reasonably expected" means, for third parties, a probability of occurrence of no less than one in ten million (14 CFR §440.3); for Government property and personnel the threshold is one in one hundred thousand [US-14CFR440]. The FAA uses MPL for launches; this chapter borrows the definition as a yardstick for a satellite re-entry, which no regime reviewed here quantifies in the same way.

Treat the number of casualties $N$ as a Poisson variable with mean $E_c$, which assumes fragments strike independently and that each strike's probability is small. Then

$$
P(N \ge n) = 1 - \sum_{k=0}^{n-1} \frac{E_c^{\,k} e^{-E_c}}{k!} ,
$$

and for small $E_c$ the leading terms are $P(N \ge 1) \approx E_c$ and $P(N \ge 2) \approx E_c^2/2$. The MPL-style casualty count is the largest $n$ with $P(N \ge n) \ge 10^{-7}$, and the MPL-style loss is that count times $V$.

The small-$E_c$ forms give closed thresholds. One casualty enters the MPL whenever $E_c \ge 10^{-7}$. A second enters when $E_c^2/2 \ge 10^{-7}$, that is

$$
E_c \ge \sqrt{2 \times 10^{-7}} = 4.472 \times 10^{-4} ,
$$

and a third when $E_c^3/6 \ge 10^{-7}$, at $E_c \ge 8.434 \times 10^{-3}$. Every spacecraft that meets the 1:10 000 criterion therefore has an MPL-style count of exactly one casualty, unless its casualty expectation is below one in ten million, which in practice means a spacecraft designed to demise entirely.

---

## 10.4 Worked example: EOSAT-1's third-party loss at re-entry

### 10.4.1 Inputs

- **Fragment list.** L2 owns EOSAT-1's survivability analysis and has not yet published it (E-6). This example uses the screening component list of Chapter 12 (`analysis/ch12_debris.py` block D8), which is partly assumed: four reaction wheels at 0.13 kg each and two star-tracker optics at 0.05 kg each inside the 0.9 kg AOCS node of `tcs.yaml`; a 0.50 kg battery pack (`tcs.yaml` comment, GomSpace BPX); a 0.25 kg imager lens and filter assembly inside the 1.1 kg payload node; 0.15 kg of fasteners. The list carried a 0.10 kg titanium thruster and valve body until 4 December 2026; EOSAT-1's iodine electric thruster has no titanium or pressurised part (S5, Chapter 14), so the item is removed.
- **Inclination.** 97.39° (`mission.yaml`), giving the screening population density of 14 people/km².
- **Value per casualty.** $V$ = €10 million [assumption, §10.3.2].
- **Thresholds.** 1 × 10⁻⁴ casualty criterion [NASA-STD-8719.14; TC-LAUNCH-REQ]; 1 × 10⁻⁷ MPL probability [US-14CFR440 §440.3]; €60 million UK baseline [UK-CAA-INS].

### 10.4.2 Method

Run `reentry_casualty()` on the list; recompute the casualty area and $E_c$ from the returned fragment geometry with an independent implementation; compute $E[L]$; compute $P(N \ge 1)$ and $P(N \ge 2)$ two ways, from the Poisson approximation and exactly as a Poisson-binomial sum over the individual fragments; find the MPL-style count; compare with the UK baseline. Script: `analysis/ch10_insurance_mpl.py`.

### 10.4.3 Results

**Table 10.2** — EOSAT-1 re-entry fragments counted by the screening (Chapter 12's assumed list).

| Component | Material (rule) | Pieces | Piece mass (kg) | Piece area (m²) | Impact energy (J) | Counted | Casualty area (m²) |
|---|---|---|---|---|---|---|---|
| Battery pack | steel cell cans | 4 | 0.025 | 0.000216 | 23.2 | yes | 1.5113 |
| Imager lens and filter | glass | 1 | 0.125 | 0.001478 | 84.7 | yes | 0.4076 |
| Reaction wheels | steel rotors | 16 | 0.0097 | 0.000115 | 6.6 | no (< 15 J) | 0 |
| Star-tracker optics | glass | 2 | 0.025 | 0.000505 | 9.9 | no (< 15 J) | 0 |
| Fasteners | steel | 75 | 0.002 | 0.000040 | 0.8 | no (< 15 J) | 0 |
| **Total** | | **5 counted** | | | | | **1.9189** |

*[Source: `analysis/ch10_insurance_mpl.json`, SpaceCDF `reentry_casualty()`, run 1 December 2026 and rerun 4 December 2026 without the former thruster body]*

The counted fragments have a surviving mass of 0.225 kg and a total casualty area of 1.9189 m². With 14 people/km² (1.4 × 10⁻⁵ people/m²):

$$
E_c = 1.9189 \times 1.4 \times 10^{-5} = 2.686 \times 10^{-5} ,
$$

or one in 37 224, a factor of 3.72 inside the 1:10 000 criterion. With the former monopropellant module's titanium thruster body the value was 3.239 × 10⁻⁵ (one in 30 873). The expected third-party loss is

$$
E[L] = 2.686 \times 10^{-5} \times 1.0 \times 10^{7} \ \mathrm{EUR} = 269 \ \mathrm{EUR} .
$$

For comparison, a re-entry exactly at the 1:10 000 criterion would have an expected loss of €1 000, and one at 1:100 000 of €100.

The probability of at least one casualty is 2.686 × 10⁻⁵ (Poisson) and 2.687 × 10⁻⁵ (exact). The probability of at least two is 3.607 × 10⁻¹⁰ from the Poisson approximation and 2.886 × 10⁻¹⁰ exactly; both are far below 10⁻⁷. The MPL-style count is therefore one casualty, by both routes, and the MPL-style loss is €10 million under the assumed $V$.

![Figure 10.2](figures/out/fig_L1_10_2_expected_loss.png)

**Figure 10.2** — Expected third-party loss and the MPL-style bound against casualty expectation, with the UK's €60 million baseline. The MPL-style bound is flat at one casualty from 10⁻⁷ to 4.472 × 10⁻⁴; EOSAT-1's screening value lies on the expected-loss line well below it.

*[Source: `analysis/ch10_insurance_mpl.py`; figure `figures/scripts/fig_L1_10_2_expected_loss.py`]*

The UK baseline is 223 380 times EOSAT-1's expected loss and 6.0 times its MPL-style loss. Read the other way, the €60 million figure is consistent with an MPL that includes a handful of casualties at the assumed $V$, or with a much higher value per casualty, plus collision and property claims that this example does not model. It is a policy figure for a standard mission and was never computed for EOSAT-1, and the CAA's provision for waiving it for low-risk missions exists because many small satellites have expected losses of this order.

### 10.4.4 Sanity checks

- **Second implementation.** The casualty area recomputed from the fragment areas is 1.919 m², and $E_c$ 2.687 × 10⁻⁵, matching SpaceCDF to rounding.
- **Floor.** Five counted pieces must give at least 5 × 0.36 = 1.80 m²; the result, 1.919 m², exceeds it by the fragments' own areas, as it must.
- **Dimensions.** m² × people/m² = people; people × €/person = €.
- **Approximation.** The Poisson value of $P(N \ge 2)$ is 1.25 times the exact value, as expected: the Poisson model lets one fragment cause two casualties, which the exact sum does not, so it overstates multiple-casualty probabilities. The difference changes no conclusion, since both are more than two orders of magnitude below 10⁻⁷.
- **Cross-chapter.** Chapter 12 reports the same $E_c$ from the same list (2.686 × 10⁻⁵, one in 37 224).

### 10.4.5 Design-review finding L1-DR-13

**Finding.** EOSAT-1's baseline contains no casualty expectation. RSSSA Schedule 1 item 12 asks for the probability of casualty in the disposal plan [CA-RSSSR], a launch provider or partner that invokes NASA-STD-8719.14 will ask for it against the 1:10 000 criterion [NASA-STD-8719.14], and every insurance and indemnity discussion in this chapter rests on it. The screening value of 2.686 × 10⁻⁵ rests on an assumed component list in which one of the two counted items, the lens assembly, is an assumption about mass and material that no EOSAT-1 configuration defines. The change to an iodine thruster removed the other assumed item, the titanium thruster body, and lowered the value from 3.239 × 10⁻⁵.

**Options.** (1) Wait for L2's analysis (E-6), keeping the screening value as a placeholder marked "estimate" in every filing draft. (2) Run NASA's DAS on the configuration's mass breakdown as a project task before the RSSSA application (2025-12-23 in the EOSAT-1 calendar). (3) Specify demisable alternatives for the counted items (demisable optics mounts), which would reduce $E_c$ but not to zero while the battery cans survive.

**Recommendation for the author.** Option 2 for the project; option 1 for the book, with L2 owning the number. The compliance register carries this as item C-15 (Chapter 11).

---

## 10.5 Cross-waivers in launch contracts

A rideshare puts dozens of parties' property and staff in one place: the launch operator, its contractors, the broker, the dispenser supplier, and every customer with its own contractors. Damage among them (a dispenser fault that damages a neighbour's satellite, an integration accident) could produce a web of claims. The US regime cuts that web by regulation. Under 14 CFR §440.17, the licensee, its contractors and subcontractors, each customer and each customer's contractors and subcontractors enter into a reciprocal waiver of claims: each waives claims against all the others, assumes financial responsibility for its own property damage and for injury or damage to its own employees, and indemnifies the others against claims by its employees, regardless of fault [US-14CFR440]. The licensee extends the waiver to its first-tier customers, each customer to its contractors and its own customers, and so on down the chain; where the United States or its contractors are involved, the FAA, the licensee and each first-tier customer also sign a waiver with the US Government.

For a university, the consequences are concrete:

- if the dispenser or the launch vehicle destroys EOSAT-1, the university cannot recover from the launch operator, the broker or the dispenser supplier, whoever was at fault; property cover (§10.2) is the only protection;
- the university waives claims against other customers, and they against it, for damage to each other's satellites during the licensed activity;
- the university must flow the waiver down to its own contractors and subcontractors involved in the launch services (a ground-station provider, a subsystem supplier present at integration) and, where it has a customer for the satellite's services, to that customer;
- the waiver covers the parties to it; it does nothing to the claims of third parties, which remain the launching States' liability under the Convention and the launch operator's insurance under §440.9.

The parties to the waiver for EOSAT-1's rideshare would be at least: the launch operator and its contractors; the broker; the dispenser supplier; the university; the university's contractors involved in launch services; and every other customer on the flight with its contractors. Where the university's role is "customer of a customer" (it contracts with a broker who is the launch operator's first-tier customer), it is a "Part 440 customer" in the regulation's terms and receives the waiver through the broker's contract.

*[Source: US-14CFR440 §440.17, eCFR current to 22 October 2026]*

---

## 10.6 The Cosmos 954 settlement

In January 1978 the Soviet satellite Cosmos 954 disintegrated over northern Canada. The claim was settled by a Protocol between Canada and the USSR, signed at Moscow on 2 April 1981 and in force on signature, under which the USSR paid Canada C$3 000 000 in full and final settlement of all matters connected with the disintegration [CA-COSMOS954]. The Protocol itself does not cite the Liability Convention; it records a negotiated settlement between the two governments.

For an engineer, the case carries over in several ways. The claim ran State to State, through diplomacy, which is the channel Article VIII of the Convention describes. The amount was negotiated between the two governments, and compensation figures cannot be read off the Convention's text. And the settlement came more than three years after the event, a reminder that the liability tail of a re-entry outlasts the mission team that flew it, which is a records-retention requirement (Chapter 11, §11.5).

---

## 10.7 What to flag in a launch services agreement

A university engineer does not negotiate the launch services agreement, but is often the first person to read its technical annexes and the one who knows which clauses interact with the spacecraft's licences. The list below is the set of questions to put to counsel and the risk office before signature; it is not a model contract.

1. **Additional insured.** Is the university, with its contractors, named as an additional insured under the launch operator's third-party liability policy, and for which period? Where does the launch phase end: separation, a fixed time after separation, or the first contact?
2. **Waiver flow-down.** Which of the university's contractors and partners must sign the cross-waiver? The ground-station providers (`orbit.yaml` stations operated by Norwegian and German organisations, E-2) may be "involved in launch services" if they support the first passes.
3. **Indemnities given by the university.** Does the agreement ask the university to indemnify the provider or broker against third-party claims arising from the satellite after separation, or against regulatory consequences of the satellite's missing licences? Is any such indemnity capped?
4. **Licence conditions precedent.** By what date must the university produce its ISED licence, RSSSA licence and export authorisations (Table 9.4), and what happens if it cannot: removal from the manifest, forfeiture of payments, a re-flight right?
5. **Property loss.** Does the agreement exclude all recovery for loss of the satellite (it usually will, through the waiver), and does the funder require property cover?
6. **Re-entry and end of life.** Does the agreement allocate any responsibility for the satellite's disposal or re-entry? It should not, but some agreements include warranties about debris-mitigation compliance that the satellite's own disposal plan must support.
7. **Governing law and disputes.** Which law governs, and does it affect the university's public-institution status or its insurer's cover?

Each answer feeds the compliance register (Chapter 11, item C-17, owned by counsel).

---

## 10.8 How you know you are compliant

- **Liability chain.** Verified by inspection: for each phase (launch, in orbit, re-entry), the register names the instrument or contract that allocates liability between the State and the operator, or records that none was found and that counsel has been asked.
- **Insurance.** Verified by a certificate naming the university as additional insured (launch) and, where required or chosen, an in-orbit policy; each certificate is filed with its period of cover.
- **Casualty expectation.** Verified by analysis with an accepted tool, its inputs under configuration control, and compared with the criteria of each regime the mission meets (1:10 000; zero for the FCC streamlined route).
- **Cross-waivers.** Verified by inspection of the signed waiver and of the flow-down to the university's contractors, with a list of parties.

---

## Summary

The Liability Convention makes launching States absolutely liable for surface damage and liable for fault in space, jointly and severally when more than one State launches. Under EOSAT-1's reference arrangement, Canada (which procures the launch) and the United States (the launch territory) are its launching States. Whether liability then passes to the operator depends on national law. In the launch phase, the US and Canadian launch regimes require the launch operator to insure third-party liability, naming customers and the Government, and the US requires reciprocal waivers of claims among all parties to a launch; Canada's draft also requires an operator indemnity. In orbit, the UK requires OSA licensees to indemnify the Government up to a licence limit, with a €60 million insurance and indemnity baseline for standard missions and, since February 2026, a mandatory liability limit in every SIA licence; no general Canadian instrument requiring insurance or indemnity from a satellite operator was found among those reviewed.

The casualty expectation of an uncontrolled re-entry is the debris casualty area times the population density under the ground track. For EOSAT-1, on Chapter 12's assumed fragment list, five fragments survive with 0.225 kg and a casualty area of 1.9189 m², giving 2.686 × 10⁻⁵ (one in 37 224), a factor of 3.72 inside 1:10 000. At an assumed €10 million per casualty the expected third-party loss is €269; the MPL-style loss, using the FAA's one-in-ten-million threshold, is one casualty, €10 million, for any casualty expectation between 10⁻⁷ and 4.472 × 10⁻⁴. The UK baseline is 6.0 times that MPL-style figure. The cross-waiver regime means that a university cannot recover from other launch parties for loss of its satellite, and must flow the waiver down to its own contractors.

---

## Problems

**10.1** Map the liability chain for surface damage by EOSAT-1 under the E-2 launch arrangement: name the launching States and the article of the Liability Convention that makes each one a launching State, the basis of their liability, the channel and time limit for a claim, and the instrument (or its absence) that links each State to the university.

**10.2** Compute the expected third-party loss of a re-entry with casualty expectations of 1:10 000 and 1:100 000, with $V$ = €10 million per casualty. By what factor does each fall below the UK's €60 million baseline?

**10.3** Compare the insurance requirements EOSAT-1 would meet in orbit in the UK (OSA) and in Canada. Express the UK figure as a multiple of EOSAT-1's expected loss and of its MPL-style loss from §10.4.

**10.4** List the parties to the reciprocal waiver of claims for EOSAT-1's rideshare under 14 CFR §440.17, and state what each waives and what it does not.

**10.5** The CAA may waive the €60 million insurance requirement for a low-risk OSA mission while the indemnity remains. For EOSAT-1, state the university's uninsured exposure to the Government in that case, and the factor by which it exceeds the MPL-style loss. Discuss why a regulator keeps the indemnity when it waives insurance.

**10.6** Find the casualty expectation at which a second casualty, and then a third, enters the MPL-style count under the one-in-ten-million threshold. Explain why every spacecraft that meets 1:10 000 has the same MPL-style count.

**10.7** The imager lens and filter fragment in Table 10.2 has a cross-sectional area of 0.001478 m². Compute its debris casualty area, and its contribution to $E_c$ at 14 people/km².

**10.8** Compute the probability of at least one casualty and of at least two casualties from EOSAT-1's re-entry by the Poisson approximation, and explain why the exact Poisson-binomial value of the second is lower.

### Answers

**10.1** Canada, as the State that procures the launch (Art. I(c)(i), through its university), and the United States, as the State from whose territory the object is launched (Art. I(c)(ii)). Absolute liability for surface damage (Art. II), joint and several (Art. V). Claim through diplomatic channels (Art. VIII) within one year of the damage or of identifying the launching State (Art. X). Launch phase: Part 440 insurance with the university as additional insured; in orbit: no general Canadian instrument found linking Canada to the university, a question for counsel.

**10.2** €1 000 and €100; factors of 60 000 and 600 000 below €60 million.

**10.3** UK: €60 million insurance and indemnity baseline; Canada: none found. The UK figure is 223 380 times the expected loss (€269) and 6.0 times the MPL-style loss (€10 million).

**10.4** The launch operator and its contractors and subcontractors; the broker (first-tier customer); the dispenser supplier; the university and its contractors involved in launch services; every other customer and its contractors; and, where the US Government is involved, the FAA. Each waives claims against the others for damage to its own property and injury to its own employees, assumes responsibility for those losses and indemnifies the others against its employees' claims, regardless of fault. None waives third-party claims, which stay with the launching States and the launch operator's insurance.

**10.5** €60 million, uninsured; 6.0 times the €10 million MPL-style loss. The indemnity protects the State against the full range of claims it bears under the Convention, while the insurance waiver relieves the operator of a premium where the expected loss is small.

**10.6** Second casualty at $E_c$ = 4.472 × 10⁻⁴; third at 8.434 × 10⁻³. Below 4.472 × 10⁻⁴ and above 10⁻⁷, $P(N \ge 1) \ge 10^{-7} > P(N \ge 2)$, so the count is one for every value between 10⁻⁷ and 1:10 000.

**10.7** $A_c = (0.6 + \sqrt{0.001478})^2 = (0.6 + 0.0384)^2 = 0.4076$ m²; contribution $0.4076 \times 1.4 \times 10^{-5} = 5.71 \times 10^{-6}$.

**10.8** $P(N \ge 1) = 2.686 \times 10^{-5}$; $P(N \ge 2) = 3.607 \times 10^{-10}$ (Poisson), 2.886 × 10⁻¹⁰ (exact). The Poisson model allows one fragment to cause more than one casualty, which the exact sum over individual fragments excludes.
