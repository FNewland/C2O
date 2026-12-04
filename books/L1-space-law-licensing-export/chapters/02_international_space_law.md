# Chapter 2 — International Space Law for Engineers

> **Recommended background.** Chapter 1 (the hierarchy of obligations and how a treaty reaches an operator). *Concurrent Spacecraft Design* (D1) §3.7 summarises the five treaties in one table; this chapter reads the articles an engineer meets and applies them to EOSAT-1. Chapter 3 continues with registration and Chapter 10 with liability insurance.

International space law is short. The five United Nations treaties on outer space fill about thirty pages, and the articles that touch a small satellite project fit on a few of them. They matter to an engineer for three reasons. They decide which States answer for a satellite and which of them pays if it causes damage, and therefore which governments will insist on licensing it. They supply the vocabulary of every national licence: "authorization and continuing supervision", "launching State", "State of registry", "due regard". And they set the frame into which General Assembly resolutions and COPUOS guidelines fit, which in turn shape the debris, registration and remote-sensing rules of later chapters. This chapter reads the operative articles, explains the regimes of absolute and fault liability, and works out the launching States and the applicable liability rule for EOSAT-1 under five launch arrangements and four damage cases.

Every statement about the treaties' content is taken from the treaty texts published by the UN Office for Outer Space Affairs (UNOOSA), and every statement about who is a party is dated to the status list as at 1 January 2026. Questions of attribution and interpretation, which this chapter points out as they arise, belong to the Government of Canada and its counsel; the engineer's task is to supply the facts that those questions turn on.

## Learning outcomes

By the end of this chapter, you will be able to:

1. State the operative provisions of the Outer Space Treaty that reach an operator (Articles I to IV and VI to IX) and the engineering obligations that follow from them
2. Determine the launching States for a launch arrangement and the liability regime, absolute or fault-based, for a given damage case
3. Explain the duties of the Rescue Agreement towards space objects that return to Earth
4. Describe the status of UN resolutions and COPUOS guidelines, including the 2019 long-term sustainability guidelines, and how they enter national law
5. Use treaty status data correctly, with a dated source

---

## 2.1 The UN system for outer space

The Committee on the Peaceful Uses of Outer Space (COPUOS) is the General Assembly's standing body for space. It works through two subcommittees, the Scientific and Technical Subcommittee and the Legal Subcommittee, each meeting once a year in Vienna, and reports to the General Assembly; its sixty-ninth session was held from 10 to 18 June 2026 and its report is document A/81/20 [UNOOSA-WEB]. UNOOSA is its secretariat. UNOOSA also keeps the UN Register of Objects Launched into Outer Space on behalf of the Secretary-General (Chapter 3) and compiles each year the status of the space treaties, which the Legal Subcommittee receives at its spring session. The 2026 compilation, giving the status as at 1 January 2026, was issued on 17 April 2026 for the sixty-fifth session of the Legal Subcommittee [UN-STATUS-26].

The five treaties were negotiated in COPUOS between 1966 and 1979 and adopted by the General Assembly, after which they were opened for signature and came into force for the States that ratified them. Since 1979 COPUOS has worked by consensus on non-binding instruments: sets of principles adopted as General Assembly resolutions, recommendations on State practice, and guidelines. These do not create obligations by themselves. They gain force when States write them into national law and licence conditions, which is how most of them reach an engineer (§2.7).

The ITU, which allocates spectrum and records frequency assignments, is a separate specialised agency in Geneva with its own treaty instruments (Chapter 4). The two systems meet at a few points; UNOOSA and the ITU have issued joint guidance for small satellites on registration and frequency management [UNOOSA-SMALLSAT], and Chapter 3 explains why a satellite appears in two different international databases.

---

## 2.2 The Outer Space Treaty

The *Treaty on Principles Governing the Activities of States in the Exploration and Use of Outer Space, including the Moon and Other Celestial Bodies* was adopted by the General Assembly on 19 December 1966 (resolution 2222 (XXI)), opened for signature on 27 January 1967 and entered into force on 10 October 1967 [UN-STATUS-26]. Canada, the United States and the United Kingdom are parties [UN-STATUS-26]. Table 2.1 summarises the articles that bear on a small satellite project.

**Table 2.1** — Articles of the Outer Space Treaty that reach a satellite operator, with the engineering consequence for a Canadian Earth-observation CubeSat.

| Article | Content (paraphrased) | Engineering consequence |
|---|---|---|
| I | Exploration and use free for all States, for the benefit of all countries; freedom of scientific investigation | Access to orbit needs no permission from other States; it is still licensed nationally (Art. VI) |
| II | No national appropriation of outer space by claim of sovereignty, use, occupation or any other means | An orbit or a frequency is used, never owned; ITU rights are rights to recognition of an assignment (Chapter 5) |
| III | Activities in accordance with international law, including the UN Charter | Brings general international law, including State responsibility, into space activities |
| IV | No nuclear weapons or weapons of mass destruction in orbit; Moon and celestial bodies for peaceful purposes only | No direct effect on an EO CubeSat; part of the reason export regimes watch space technology (Chapter 8) |
| VI | States bear international responsibility for national activities, governmental or not; non-governmental activities need authorisation and continuing supervision by the appropriate State | The root of every licence; Canada must authorise and supervise EOSAT-1 for its whole life |
| VII | A State that launches or procures a launch, or from whose territory or facility an object is launched, is internationally liable for damage it causes | Developed in detail by the Liability Convention (§2.3) |
| VIII | The State of registry retains jurisdiction and control over the object; ownership is unaffected; found objects are returned | Canada's law applies to EOSAT-1 in orbit; returned fragments go back to Canada (§2.4) |
| IX | Cooperation and due regard to the interests of other States; avoid harmful contamination; consult before potentially harmful interference | Basis for debris mitigation, conjunction coordination and the duty to consult before a hazardous activity |
| XI | Inform the Secretary-General, the public and the scientific community of the nature, conduct, locations and results of activities, to the extent feasible | Basis for registration practice and public information on missions (Chapter 3) |

*[Source: UN-OST]*

### 2.2.1 Freedom of use and non-appropriation

Articles I and II together mean that no State can claim an orbit, and no State needs another's consent to put a satellite into one. The practical limits on that freedom come from other instruments. The ITU Radio Regulations decide whether a satellite may transmit on a frequency without interfering with others (Chapters 4 and 5); national licences decide whether an operator may launch and operate at all; and the due-regard obligation of Article IX, read with debris guidelines, constrains how an orbit is used and left.

Non-appropriation also explains the language of the ITU system. An administration that records a frequency assignment in the Master International Frequency Register obtains international recognition of that assignment and, in some procedures, priority in coordination. It does not acquire the frequency or the orbit. A team that speaks of "owning a slot" has borrowed a commercial idiom that the treaty excludes.

### 2.2.2 Article VI: responsibility, authorisation and continuing supervision

Article VI does two things. It makes a State Party internationally responsible for "national activities in outer space", including those of non-governmental entities, and for ensuring that they conform to the treaty. And it requires that the activities of non-governmental entities be subject to "authorization and continuing supervision by the appropriate State Party" [UN-OST, Art. VI]. The treaty does not define "national activities" or "appropriate State". In State practice the State of the operator's nationality, the State from whose territory the activity is conducted and the State of registry are the usual candidates, and the General Assembly has asked States to authorise activities carried out from their territory and, where another State is not already exercising jurisdiction, activities carried out elsewhere by their citizens and companies [UN-RES68-74, para. 2].

For EOSAT-1 the chain is direct. A Canadian university operates it from Ottawa, so its activities are Canadian national activities, and Canada authorises and supervises them through the licences of Chapter 1: ISED's space station licence with its conditions on direction and control, reporting and disposal [ISED-N2], and GAC's RSSSA operating licence with its reporting duties [CA-RSSSR]. "Continuing" supervision is what the reporting conditions implement: the annual report, the 21-day incident report and the decommissioning notice are the means by which Canada knows, year by year, that the activity it authorised is still being conducted as authorised.

### 2.2.3 Articles VII and VIII: liability, jurisdiction and control

Article VII states the liability principle in one sentence: a State Party that launches or procures the launching of an object, and a State Party from whose territory or facility an object is launched, is internationally liable for damage the object or its parts cause to another State Party or its natural or juridical persons, on Earth, in the air or in outer space [UN-OST, Art. VII]. The Liability Convention (§2.3) develops this into a working regime.

Article VIII gives the State on whose registry an object is carried jurisdiction and control over it while it is in space, and states that ownership is not affected by launch or by return to Earth; objects found beyond the State of registry's territory are returned to it, with identifying data supplied on request [UN-OST, Art. VIII]. Jurisdiction and control means that Canadian law governs EOSAT-1 in orbit and that Canada, as State of registry, is the State other governments deal with about it.

### 2.2.4 Article IX: due regard and harmful contamination

Article IX asks States to conduct their activities "with due regard to the corresponding interests of all other States Parties", to avoid harmful contamination of outer space and adverse changes in the Earth's environment, and to consult before an activity that would cause potentially harmful interference with the activities of other States [UN-OST, Art. IX]. Its words are general and no claim has been decided on them. Their engineering content arrives through later instruments that cite them: the COPUOS debris mitigation guidelines, the IADC guidelines, the 2019 long-term sustainability guidelines (§2.7), and national licence conditions such as ISED's requirements to assess the orbital environment, register with a space situational awareness service, respond to conjunction alerts and cooperate with other operators [ISED-SMSE-009-26, D1, D4, D5]. A conjunction screening procedure in an operations plan is, at its root, an Article IX measure.

---

## 2.3 The Liability Convention

The *Convention on International Liability for Damage Caused by Space Objects* was adopted on 29 November 1971 (resolution 2777 (XXVI)) and entered into force on 1 September 1972; it has 100 parties as at 1 January 2026 [UN-STATUS-26]. It answers four questions: who is liable, on what standard, for what damage, and by what procedure a claim is made.

### 2.3.1 The launching State

A "launching State" is (i) a State which launches or procures the launching of a space object, or (ii) a State from whose territory or facility a space object is launched; "launching" includes attempted launching; a "space object" includes its component parts and its launch vehicle and parts [UN-LIAB, Art. I]. The Registration Convention uses the same definition [UN-REG, Art. I]. There are therefore four tests: *launches*, *procures*, *territory* and *facility*, and any State that meets at least one of them for an object is a launching State of that object. A single object commonly has more than one launching State, and the status is permanent: a State that was a launching State at launch remains one for as long as the object exists.

Two of the tests are factual and easy to apply. *Territory* and *facility* look at where the launch took place and who owned the launch platform. The other two need a judgement about attribution. When a private company in State A operates the launch vehicle, State A is usually regarded as the State that *launches*, because the launch is a national activity of State A under Article VI of the Outer Space Treaty. When a university in State B buys a rideshare slot, whether State B *procures* the launch is a question of whether its national's act is attributed to it. The General Assembly, recognising that space activities now include "partnerships formed by non-governmental entities from one or more countries", recommended in 2004 that States enact national laws for authorisation and supervision and that they consider agreements on joint launches, while noting expressly that its resolution is not an authoritative interpretation of the Conventions [UN-RES59-115]. Figure 2.1 sets out the tests as a decision procedure.

![Figure 2.1](figures/out/fig_L1_02_1_launching_state.png)

**Figure 2.1** — Deciding whether a State is a launching State for a space object. Any "yes" makes it one; the tests are not exclusive and a State can meet several. The *procures* test is the one that needs a judgement about attribution when private parties buy launches.

*[Source: UN-LIAB, Arts I, V; UN-REG, Arts I, II]*

Canada's own practice indicates how it reads the *procures* test for privately bought rideshares. In a registration submitted on 23 September 2024 Canada registered, as State of registry, satellites launched on 11 November 2023 from Vandenberg Space Force Base on a commercial Falcon 9 rideshare, among them the University of Toronto Aerospace Team's HERON Mk. II, listing the United States as the other launching State [CA-SER-E-1221]. Only a launching State can be the State of registry [UN-REG, Art. I(c)], so by registering Canada treated itself as a launching State of those objects, on no basis other than its nationals having procured their launch.

### 2.3.2 Absolute and fault liability

The Convention applies two standards, depending on where the damage happens.

- **Absolute liability** applies to damage caused "on the surface of the earth or to aircraft in flight": the launching State pays compensation without proof of fault [UN-LIAB, Art. II]. It can be exonerated only to the extent that the damage resulted from gross negligence or intentional acts of the claimant, and never if the launching State's activity was itself contrary to international law [UN-LIAB, Art. VI].
- **Fault liability** applies to damage caused elsewhere than on the surface of the Earth to a space object of another launching State or to persons or property on board it: the launching State is liable only if the damage is due to its fault or the fault of persons for whom it is responsible [UN-LIAB, Art. III].

When a collision in orbit between two States' objects causes damage to a third State, the launching States of both objects are jointly and severally liable to the third State: absolutely for damage on the Earth's surface or to aircraft, and on the basis of fault for damage to the third State's space objects; between themselves, they share the burden in proportion to their fault, or equally if fault cannot be apportioned [UN-LIAB, Art. IV].

Article VII excludes two classes of victim: nationals of the launching State itself, and foreign nationals participating in the operation of the object or invited into the vicinity of a planned launch or recovery area [UN-LIAB, Art. VII]. Damage by a Canadian satellite to a Canadian farm is therefore outside the Convention altogether and falls under Canadian domestic law, which is one reason national regimes ask operators for insurance and indemnities (Chapter 10).

"Damage" means loss of life, personal injury or other impairment of health, and loss of or damage to property of States, persons or international organisations [UN-LIAB, Art. I(a)]. Compensation is determined by international law and the principles of justice and equity so as to restore the claimant to the condition that would have existed had the damage not occurred [UN-LIAB, Art. XII].

The difference between the two standards matters to design and operations. On the ground the launching States pay without proof of fault, so a national regulator limits the probability of ground casualties directly, through re-entry casualty-risk thresholds and debris footprint analyses (Chapter 12). In orbit a claimant must prove fault, and fault in practice means departing from the standard of care that the community recognises; conjunction screening, a documented collision-avoidance procedure, ephemeris sharing and timely disposal are the evidence that an operator met it. EOSAT-1's SSA service registration and conjunction procedure (Chapter 13) are therefore also its defence against a fault claim.

### 2.3.3 Joint launches and the claims procedure

When two or more States jointly launch an object, they are jointly and severally liable; the State from whose territory or facility the object is launched is regarded as a participant in a joint launch, and a State that has paid can seek indemnification from the other participants, who may agree among themselves how to apportion the burden without affecting the claimant's right to recover the whole from any of them [UN-LIAB, Art. V]. A rideshare launch from a US site is in this sense a joint launch of every payload by the United States and by each payload's procuring State.

Claims are made between States. A State whose nationals suffer damage presents the claim to a launching State through diplomatic channels, or through the Secretary-General if the two have no diplomatic relations and both are UN members; if the State of nationality does not claim, the State in whose territory the damage occurred may, and failing both, the State of the victims' permanent residence [UN-LIAB, Arts VIII, IX]. No exhaustion of local remedies is required, but a State cannot pursue the same damage under the Convention and in the launching State's courts at the same time [UN-LIAB, Art. XI].

The Convention sets time limits at each step [UN-LIAB, Arts X, XIV, XV, XIX]:

1. the claim must be presented within one year of the damage or of the identification of the liable launching State (Art. X);
2. if diplomatic negotiation has not settled it within one year of the claimant's notice that its documentation is submitted, either party can ask for a Claims Commission (Art. XIV);
3. each party appoints a member within two months, and if the chair is not agreed within four months, either party can ask the Secretary-General to appoint one within a further two months (Art. XV);
4. the Commission gives its decision or award within one year of its establishment unless it finds an extension necessary (Art. XIX), and the award is binding only if the parties have so agreed, otherwise it is recommendatory.

Adding the longest permitted interval at each step gives 12 + 12 + 6 + 12 = 42 months from damage to an award, 3.5 years (1 277 days for damage on 1 January 2027, the date used in `analysis/ch02_launching_states.py`). The figure describes the Convention's procedure and predicts nothing, since most States settle by negotiation.

The one claim for damage by a space object that has been settled between States illustrates the route. The Soviet satellite Cosmos 954, which carried a nuclear reactor, disintegrated over Canadian territory in January 1978, scattering radioactive debris across the Northwest Territories. Canada presented a claim to the Soviet Union through diplomatic channels, and the two governments settled it by a protocol signed in Moscow on 2 April 1981, under which the Soviet Union paid three million Canadian dollars "in full and final settlement of all matters connected with" the disintegration [CA-COSMOS954]. The protocol names no article of the Convention and no Claims Commission was formed; the settlement was reached through the diplomatic stage, which is where the Convention intends most claims to end. Canada's claim document, which sets out the legal grounds it relied on, is published in *International Legal Materials* (1979), a closed source listed here as further reading only.

*[Source: UN-LIAB; CA-COSMOS954; timeline computed in `analysis/ch02_launching_states.py`]*

---

## 2.4 The Rescue Agreement and the return of objects

The *Agreement on the Rescue of Astronauts, the Return of Astronauts and the Return of Objects Launched into Outer Space* was adopted on 19 December 1967 and entered into force on 3 December 1968; it has 100 parties as at 1 January 2026 [UN-STATUS-26]. For an uncrewed satellite only Article 5 matters, and it sets four duties on a Contracting Party in whose territory, or on the high seas or other place outside any State's jurisdiction, a space object or its parts return to Earth [UN-RESCUE, Art. 5]:

1. notify the launching authority and the Secretary-General;
2. if the object is in its territory, take practicable steps to recover it at the request of the launching authority, with that authority's assistance if requested;
3. on request, return objects found outside the launching authority's territory, or hold them at its disposal, the launching authority furnishing identifying data before return;
4. where the object is believed hazardous or deleterious, notify the launching authority, which must immediately take effective steps, under the direction and control of the State where it lies, to eliminate the danger.

The expenses of recovery and return are borne by the launching authority [UN-RESCUE, Art. 5(5)], defined as the State responsible for launching [UN-RESCUE, Art. 6].

EOSAT-1 is designed to burn up on re-entry, but small dense parts of a CubeSat can survive (Chapter 12 and volume L2, *Space Sustainability*, give the casualty analysis). The operator should be able to furnish identifying data for surviving parts on request, which argues for a parts list that records which components are expected to survive, with their materials and markings, and Canada, as State of registry and a launching State, may be asked to pay recovery costs, which is a further reason for a national regulator to want a re-entry analysis before launch.

---

## 2.5 The Registration Convention, in brief

The *Convention on Registration of Objects Launched into Outer Space* (adopted 12 November 1974, in force 15 September 1976, 77 parties as at 1 January 2026) requires each launching State to keep a national registry of the objects it launches into Earth orbit or beyond and to furnish to the Secretary-General, for each object on its registry, the launching States, a designator, the date and location of launch, basic orbital parameters and the general function [UN-REG, Arts II, IV; UN-STATUS-26]. Where there are several launching States they jointly determine which registers [UN-REG, Art. II(2)]. Registration makes a State the State of registry and so the holder of jurisdiction and control under Article VIII of the Outer Space Treaty. Chapter 3 works through the registration of EOSAT-1 in full.

---

## 2.6 The Moon Agreement, and why it matters little for low Earth orbit

The *Agreement Governing the Activities of States on the Moon and Other Celestial Bodies* was adopted on 5 December 1979 (resolution 34/68) and entered into force on 11 July 1984 [UN-STATUS-26]. It has 17 parties and 4 further signatories as at 1 January 2026; Saudi Arabia withdrew with effect from 5 January 2024 [UN-STATUS-26]. Canada, the United States and the United Kingdom are not parties, and India has signed without ratifying [UN-STATUS-26]. Its provisions concern the Moon and other celestial bodies, so it places no obligation on a satellite in low Earth orbit. An engineer meets it chiefly in debates about lunar resources, which lie outside this volume.

---

## 2.7 Resolutions and guidelines

Since 1979 the UN's space instruments have all been resolutions and guidelines. They bind no State by their own force; their effect on an engineer comes through the national laws and licence conditions that adopt them. Four sets of resolutions and one set of guidelines appear in this book (Figure 2.2).

![Figure 2.2](figures/out/fig_L1_02_2_treaties.png)

**Figure 2.2** — The five UN space treaties, from adoption by the General Assembly (open circle) to entry into force (filled circle), with the resolutions and guidelines used in this book: 41/65 (remote-sensing principles, 1986), 59/115 (application of the concept of the launching State, 2004), 62/101 (registration practice, 2007), 68/74 (national legislation, 2013) and the COPUOS long-term sustainability guidelines (2019). Right: parties and signatories as at 1 January 2026.

*[Source: UN-STATUS-26; UN-RES41-65; UN-RES59-115; UN-RES62-101; UN-RES68-74; UN-LTS; data in `analysis/ch02_launching_states.json`]*

- **Principles Relating to Remote Sensing of the Earth from Outer Space (resolution 41/65, 1986).** Fifteen principles defining remote sensing, primary data, processed data and analysed information, and setting expectations on the sensing State: activities for the benefit of all countries, conducted in accordance with international law and ITU instruments, with international cooperation, and with the sensed State given access to primary and processed data concerning its territory "on a non-discriminatory basis and on reasonable cost terms" as soon as they are produced [UN-RES41-65, Principles I, II, III, XII]. Canada's RSSSA (Chapter 7) regulates the same activities from the national side. EOSAT-1's open-data policy (EOSAT1_EXTENSIONS E-3) [EXTENSION] meets Principle XII for processed data as a by-product of its design.
- **Application of the concept of the "launching State" (resolution 59/115, 2004).** Recommends national laws for authorisation and continuing supervision of non-governmental activities, agreements on joint launches, and information on practice for on-orbit transfers of ownership [UN-RES59-115].
- **Recommendations on registration practice (resolution 62/101, 2007).** Recommends harmonised registration information (COSPAR designator, UTC launch date, kilometres, minutes and degrees for orbital parameters), additional information (change of status, decay date, disposal), and practice for joint launches and changes of supervision; it led UNOOSA to issue the model registration form [UN-RES62-101; UN-REGFORM]. Chapter 3 applies it.
- **Recommendations on national legislation (resolution 68/74, 2013).** Lists the elements of a national regulatory framework: scope; jurisdiction over activities from the State's territory and authorisation of its nationals' activities abroad; a competent authority with clear conditions; conditions consistent with the treaties and "in line" with the COPUOS Space Debris Mitigation Guidelines; continuing supervision and enforcement; a national registry; recourse against operators, with insurance and indemnification; and supervision through transfers of ownership in orbit [UN-RES68-74].
- **Guidelines for the Long-term Sustainability of Outer Space Activities (2019).** Twenty-one guidelines adopted by COPUOS and annexed to its 2019 report (A/74/20), including guidelines A.1 to A.5 on national policy and regulatory frameworks (among them the use of spectrum and the registration of space objects) and B.1 to B.10 on the safety of space operations (among them orbital data sharing, conjunction assessment and post-mission disposal) [UN-LTS].

Whether a guideline binds a Canadian licensee is a question of whether a Canadian instrument has adopted its content. The long-term sustainability guidelines on conjunction assessment and data sharing, for example, have no force of their own in Canada, but their content is now carried by ISED's condition requiring registration with an SSA service, current ephemerides, response to conjunction alerts and a 24/7 contact [ISED-N2, condition 16; ISED-SMSE-009-26, D4, D5]. Problem 2.6 asks for this argument to be made with references.

---

## 2.8 Who the treaties bind: parties and status

A treaty binds only its parties, and in the space treaties a few international organisations also accept the rights and obligations by declaration. Table 2.2 gives the totals and the position of the countries this book meets most.

**Table 2.2** — Participation in the five UN space treaties as at 1 January 2026 (R = party; S = signature only; – = neither).

| | OST | Rescue | Liability | Registration | Moon |
|---|---|---|---|---|---|
| Parties (R) | 118 | 100 | 100 | 77 | 17 |
| Signature only (S) | 23 | 23 | 18 | 3 | 4 |
| Declarations by organisations (D) | – | 3 | 4 | 4 | 0 |
| Canada | R | R | R | R | – |
| United States | R | R | R | R | – |
| United Kingdom | R | R | R | R | – |
| Denmark | R | R | R | R | – |
| Norway | R | R | R | R | – |
| India | R | R | R | R | S |
| Australia | R | R | R | R | R |
| Chile | R | R | R | R | R |

*[Source: UN-STATUS-26 (A/AC.105/C.2/2026/CRP.9/Rev.1, 17 April 2026)]*

Between the 2025 and 2026 compilations the Outer Space Treaty gained two parties and the Registration Convention one [UN-STATUS-25; UN-STATUS-26]; UNOOSA's depositary notices for 2025 record accessions by Latvia and Malaysia to the Outer Space Treaty and by Ecuador and Malaysia to the Registration Convention [UNOOSA-STATUS-WEB]. The Registration Convention total rose by one where the notices suggest two, a difference neither UNOOSA source explains; a compliance register records such a discrepancy rather than resolving it by guesswork. Counts therefore go stale within a year, and a figure quoted without its "as at" date cannot be checked. D1 §3.7 quotes 116 parties to the Outer Space Treaty, which was correct at 1 January 2025.

Participation decides who can claim and who must pay. A State that is not party to the Liability Convention can neither claim under it nor be held to it, although general international law and Article VII of the Outer Space Treaty may still apply between Outer Space Treaty parties. For EOSAT-1, every State that appears in the launch scenarios and damage cases of §2.9 (Canada, the United States, India, the Netherlands) is a party to the Outer Space Treaty, the Liability Convention and the Registration Convention as at 1 January 2026 [UN-STATUS-26].

---

## 2.9 Worked example: launching States and liability for EOSAT-1

### 2.9.1 Inputs

- **Operator and registry.** EOSAT1_EXTENSIONS E-2 [EXTENSION]: operated by a Canadian university from Ottawa; State of registry Canada.
- **Launch arrangements.** The baseline of E-2 (a US commercial rideshare from a US site, bought through a US broker) and five alternatives, including the arrangement of D1 Problem 3.8 (an Indian launch through a Dutch broker) and a launch from a future Canadian site under Bill C-28 (not in force on 1 December 2026 [CA-C28]).
- **Treaty status.** Table 2.2 (all States concerned are parties to the three relevant treaties).
- **Rule.** Liability Convention Article I(c), with the four tests of §2.3.1; Articles II to VII for the damage cases.

### 2.9.2 Method

For each arrangement, list every actor (launch provider, launch site, buyer, broker), the State to which each is attributed, and which of the four tests that attribution supplies. Mark an attribution as contestable where it rests on treating a private party's purchase as the procurement by its State. A State is a launching State if any of its attributions supplies a test; a State whose only basis is contestable is listed separately. The script `analysis/ch02_launching_states.py` performs the bookkeeping; the judgement about attribution is encoded in it explicitly so that a reviewer can change it and rerun.

### 2.9.3 Results

**Table 2.3** — Launching States of EOSAT-1 under six launch arrangements (L launches, P procures, T territory, F facility). States in italics are launching States only through the *procures* test applied to a private purchase.

| Arrangement | Launching States (tests) | Certain | Possible |
|---|---|---|---|
| S1 E-2 baseline: US rideshare from a US site, US broker | United States (L, T, F, P); *Canada* (P) | 1 | 2 |
| S2 Indian launch, contract with the Indian launch company | India (L, T, F); *Canada* (P) | 1 | 2 |
| S3 Canadian launcher from a Canadian site (Bill C-28 in force) | Canada (L, P, T, F) | 1 | 1 |
| S4 US company's launcher from a Canadian site | Canada (T, F, P); United States (L) | 2 | 2 |
| S5 US rideshare from a US site, broker in a third State X | United States (L, T, F); *Canada* (P); *State X* (P) | 1 | 3 |
| S6 D1 Problem 3.8: Indian launch, Dutch broker | India (L, T, F); *Canada* (P); *Netherlands* (P) | 1 | 3 |

*[Source: UN-LIAB, Art. I; attribution as encoded in `analysis/ch02_launching_states.py`]*

In every arrangement the State of the launch site is a launching State with certainty. Canada is a launching State with certainty only when the launch is from Canadian territory (S3, S4); otherwise its status rests on its nationals' procurement. Canada's practice of registering privately procured rideshare payloads, with the launch-site State listed as the other launching State [CA-SER-E-1221], shows that it accepts that status, so for planning purposes EOSAT-1 should be treated as having two launching States in the baseline, Canada and the United States, jointly and severally liable under Article V.

A broker adds a possible launching State. Whether the Netherlands in S6, or State X in S5, "procures" the launch because a company incorporated there signs the launch contract on the operator's behalf is unsettled, and it is exactly the case resolution 59/115 had in mind when it encouraged agreements on joint launches [UN-RES59-115, para. 2]. The engineer's contribution is to document the contractual chain (who signed with whom, for what, and in which jurisdiction) so that counsel can answer it.

Table 2.4 applies the Liability Convention to four damage cases under the baseline arrangement S1.

**Table 2.4** — Liability regime for four damage cases, baseline arrangement S1 (launching States Canada and the United States).

| Case | Applicable rule | Who claims, against whom | What must be shown |
|---|---|---|---|
| D1 A surviving fragment of EOSAT-1 damages property in a third State Z | Art. II absolute; Art. V joint and several | Z against Canada or the US, or both, through diplomatic channels (Arts VIII, IX), within one year (Art. X) | Damage and causation; no fault needed |
| D2 EOSAT-1 collides with State Y's satellite in orbit | Art. III fault | Y against Canada or the US | Fault of a launching State or of persons for whom it is responsible |
| D3 Debris from D2 falls on State Z | Art. IV(1)(a) absolute, joint and several for the launching States of both satellites | Z against any of Canada, the US and Y | Damage and causation; burden shared by fault between the satellites' launching States (Art. IV(2)) |
| D4 A fragment damages a farm in Canada | Art. VII(a): the Convention does not apply to damage to nationals of a launching State | No international claim; Canadian domestic law | As domestic law requires |

*[Source: UN-LIAB, Arts II–X; `analysis/ch02_launching_states.py`]*

Case D4 has a twist when the farm is in the United States. The US is a launching State of EOSAT-1, so damage to US nationals is excluded as against the US by Article VII(a); whether the exclusion also prevents the US from claiming against Canada, the other launching State, is a question of interpretation on which this book takes no position. It is one more reason for the launch contract and the national licences to allocate third-party risk among the parties in advance (Chapter 10).

### 2.9.4 Sanity checks and the D1 problem

- *Limiting case.* With everything Canadian (S3) the four tests collapse onto one State, and the regime reduces to Canada's domestic law for damage in Canada (Art. VII) and to Canada's liability alone for damage elsewhere. The script returns one launching State, as expected.
- *Consistency with practice.* For the closest real case, Canadian payloads on a US rideshare from Vandenberg, the script's baseline (Canada and the United States) matches the launching States listed in Canada's registration [CA-SER-E-1221].
- *Arithmetic.* The claim timeline sums 12 + 12 + 6 + 12 months to 42 months; the date arithmetic gives 1 277 days from 2027-01-01 to 2030-07-01, which is 3.50 years of 365.25 days.

D1 Problem 3.8 asks which States are launching States when a Canadian university CubeSat is launched on an Indian PSLV through a Dutch broker and later collides with a defunct Russian upper stage. Arrangement S6 gives the answer: India with certainty, Canada through procurement, and the Netherlands possibly. Two refinements to D1's framing follow from this chapter. D1's summary table states that Canada "as launching state" is liable for damage caused by Canadian satellites; that holds only to the extent that Canada is a launching State of the satellite in question, and India is jointly and severally liable with it under Article V. And in the collision, the CubeSat's launching States could claim against Russia (the launching State of the stage) only by proving fault under Article III, which for a defunct stage launched before modern debris guidelines would be difficult; conversely Russia could claim against them only on proof of the CubeSat operator's fault. The registration question has a definite answer only once the launching States agree which of them registers (Article II(2) of the Registration Convention); Canadian practice, and E-2 for EOSAT-1, make it Canada.

---

## 2.10 How you know you are compliant

The treaties impose no obligation that an operator can satisfy directly, so compliance at this level is demonstrated through the national instruments that implement them. Three records show it for EOSAT-1. The **launching-State analysis** (Table 2.3), with the contractual chain behind it, is reviewed by the university's counsel before the launch contract is signed and given to the CSA with the registration request. The **national authorisations** that implement Article VI (the ISED and RSSSA licences) are verified as filings and records (Chapter 1). And the **operational measures** that give content to Article IX and form the defence against a fault claim under Article III (SSA registration, conjunction response, ephemeris sharing, disposal) are verified by record during operations: the conjunction log, the SSA agreement and the disposal report.

---

## Summary

The Outer Space Treaty makes Canada internationally responsible for EOSAT-1 and requires it to authorise and continuously supervise the mission (Art. VI), gives Canada as State of registry jurisdiction and control (Art. VIII), and asks for due regard to other States' interests (Art. IX), which reaches the operator through debris and SSA licence conditions. The Liability Convention defines a launching State by four tests (launches, procures, territory, facility), imposes absolute liability for damage on the Earth's surface or to aircraft and fault liability for damage to other space objects, makes joint launchers jointly and severally liable, excludes damage to the launching State's own nationals, and routes claims between States through diplomatic channels and, failing settlement, a Claims Commission, with a longest procedural path of 42 months from damage to award. The Rescue Agreement obliges States where an object lands to notify and return it, at the launching authority's cost. Resolutions 41/65, 59/115, 62/101 and 68/74 and the 2019 long-term sustainability guidelines bind no one by themselves and shape national law.

As at 1 January 2026 the treaties have 118, 100, 100, 77 and 17 parties. For EOSAT-1 launched on a US rideshare, the launching States are the United States, with certainty, and Canada, through its nationals' procurement, a status Canada's own registration practice accepts; a broker incorporated in a third State adds a possible third launching State whose status is unsettled.

---

## Problems

**2.1** For each arrangement, list the launching States and say which State should register: (a) a Canadian company's satellite launched on a Japanese launcher from Japan under a contract with the Japanese launch company; (b) a Danish university's satellite launched from Canada on a Canadian launcher; (c) a Canadian university's satellite deployed from the International Space Station after delivery on a US cargo vehicle launched from the US; (d) a Canadian satellite launched from a sea platform owned by a Norwegian company in international waters.

**2.2** A fragment of an upper stage launched from French Guiana by a European launch company on behalf of a US customer damages a farm building in Canada. Identify the possible claimant, the respondent State or States and the channel, and compute the latest date for presenting the claim if the damage occurs on 14 March 2027 and the launching States are identified the same day.

**2.3** Two satellites collide at 780 km. One is Canadian. Explain what Canada would have to prove under Article III to recover for the loss of its satellite, and list the operational records an operator should keep so that the question of fault can be answered either way.

**2.4** Write the chain from Article VI of the Outer Space Treaty to the EOSAT-1 mission team, naming each instrument (treaty, statute, regulation, procedure, condition) that implements authorisation and each that implements continuing supervision.

**2.5** Using Table 2.2, compare the treaty participation of India, Australia and Canada, and explain what the difference in the Moon Agreement column means for a low-Earth-orbit mission. By how many parties did the Outer Space Treaty grow between the 1 January 2025 and 1 January 2026 compilations, and why should a document quoting "116 parties" give its date?

**2.6** Argue whether the 2019 long-term sustainability guidelines are binding on a Canadian space station licensee. Support your argument with the specific ISED instruments that adopt or do not adopt the content of guidelines B.1 to B.10.

**2.7** Read the 1981 Canada–USSR protocol on Cosmos 954. State the amount paid, the date and the Convention stage at which the claim ended, and explain why the absence of a Claims Commission is consistent with the procedure of Articles IX to XIV.

**2.8** Compute the longest interval the Convention allows between damage on 1 July 2028 and a Claims Commission award, assuming the claim is presented on the last permitted day and no step finishes early. Give the award date.

### Answers

**2.1** (a) Japan (L, T, F) with certainty; Canada through procurement; Canada registers by practice, subject to agreement with Japan. (b) Canada (L, T, F) with certainty; Denmark through procurement; the two must agree, and the State that will supervise operations under Art. VI (Denmark, if operated from Denmark) is the natural State of registry (resolution 62/101 para. 3(c)). (c) The US (L, T) for the cargo launch with certainty and Canada through procurement; deployment from the ISS raises further questions of attribution for counsel; Canada registers by practice. (d) The State to which the platform's owner is attributed (Norway, facility test) and the State of the launch operator; Canada through procurement; no territory test applies in international waters.

**2.2** Claimant: Canada (damage on its territory to its nationals' property; Art. VIII). Respondents: France (territory, if French Guiana is the launch site), the State of the launch company (launches), and the US (procures), jointly and severally; diplomatic channels (Art. IX). Latest presentation date: 14 March 2028 (Art. X(1)).

**2.3** Canada must show that the damage was due to the fault of the other satellite's launching State or of persons for whom it is responsible, for example a failure to act on a conjunction warning or to dispose of the satellite as licensed. Records: SSA alerts received and responses, ephemerides shared, manoeuvre decisions and their timing, contact attempts with the other operator, the disposal plan and its status.

**2.4** Authorisation: OST Art. VI; *Radiocommunication Act*; *Radiocommunication Regulations*; CPC-2-6-02; ISED space station licence. RSSSA; SOR/2007-66; GAC operating licence. Continuing supervision: N2 conditions 9, 15, 16, 19.1, 19.2, 19.3; RSSSA ss. 14–15 powers and SOR/2007-66 ss. 15 and 23 reports.

**2.5** All three are parties to the four main treaties; Australia is also a party to the Moon Agreement and India a signatory only. The Moon Agreement concerns the Moon and celestial bodies and imposes nothing on a LEO mission. The OST grew by two parties (116 to 118); counts change yearly, so an undated count cannot be checked.

**2.6** Not binding by their own force (COPUOS guidelines, A/74/20). Their content on SSA, data sharing and conjunction response binds a licensee through N2 condition 16 and SMSE-009-26 D4 and D5; disposal through N2 condition 15; other B guidelines (for example on space weather data) have no Canadian counterpart and remain voluntary.

**2.7** C$3 000 000, signed 2 April 1981 at Moscow (CTS 1981 No. 8), "in full and final settlement". The claim ended at the diplomatic stage of Art. IX; a Commission is formed only at a party's request after one year without settlement (Art. XIV), so a negotiated settlement makes one unnecessary.

**2.8** 42 months: claim by 2029-07-01, commission requested 2030-07-01, established by 2031-01-01, award by 2032-01-01.
