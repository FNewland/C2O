# Controlled goods and export control screening of C2O

**Repository:** `FNewland/C2O` as checked out on 2026-12-04 (books, tools, sim, design, deploy).
**Prepared for:** Franz Newland, to take to the University of Ottawa's export control office and, if needed, to the Controlled Goods Program (PSPC).
**Status:** screening only. This is an engineering reading of the instruments listed in §7, made so that the university and the regulators can check it. It is not legal advice and not a determination. Where the text below says "on the plain reading", a regulator could read the provision differently; the questions in §6 ask them to confirm.

Companion files: `CONTRIBUTOR_RULES.md` (one-page rules for authors and agents) and `EXPORT_CHECK_SPEC.md` (specification of an automated repository check).

## Status (2026-12-04)

The author approved the edits of §5 and chose propulsion option 2 of §4.1: EOSAT-1 moves from the LMP-103S (ADN) monopropellant module to an iodine electric thruster, solid-stored and below USML XV(e)(11)(iv). The propulsion design itself is in `EOSAT1_IODINE_BASELINE.md` and is owned by S5. The sections below are kept as written on the day of the review; where they say "proposed" or "not applied", read this status.

- **Applied:** E1, E2 and E3 (L1 Chapters 8 and 11, with new finding L1-DR-21 recording the change of propulsion and the monopropellant case kept as a worked example; Appendix F, Appendix B and Chapter 14 follow); E4 (`regulatory.py` export assessment) and E5 (`bom_generator.py` rules EC-CGP-PROP, EC-CGP-PROPELLANT, EC-CGP-5504G, EC-CGP-ITAR, with `services/cgp.py`); the §4.3 `cgp` field on every `spacecdf-kb` component, with the HPGP-01 entry corrected from "nitrogen" to the ECAPS 100 mN HPGP (LMP-103S) and marked a controlled good; E8 (`payload.yaml` `fpa_cooler_type: thermoelectric`, closing L1-DR-10 consistently with P1-DR-15); E9 (S6 Chapter 10 and Appendix A); E10 (root `README.md`).
- **E6** was applied earlier: the three CONFIDENTIAL documents (`installation_guide.pdf`, `software_architecture.pdf`, `EOSAT1_Commissioning_Procedures.docx`) are relabelled "Public · CC BY 4.0".
- **E7** is superseded by option 2: with no monopropellant in the baseline, the controlled-goods note of option 1 is not added to S5 or `prop.yaml`.
- With these changes EOSAT-1 as specified contains no controlled goods, unless it carries ITAR (USML) parts or 5504.2.g microcircuits. Questions C1 to C5 and U1 to U6 of §6 remain open with PSPC and the university.

---

## 1. Verdict

Nothing on the platform as it exists today is a controlled good under the *Defence Production Act* schedule. The platform holds no hardware, no propellant and no US ITAR technical data, and everything it serves is published without restriction on further dissemination (GPL-3.0, MIT, CC BY 4.0 on public GitHub). Published technology and software are outside every route into the schedule: the General Technology Note for the 1-9.E technology that item 5504.2.a.ii brings in, the Group 6 General Technology Note, the note to 2-22 for Group 2, and 22 CFR 120.33(b) and 120.34 for US technical data under schedule section 2.

One design choice would cross the line if anyone built to it. EOSAT-1's reference propulsion is an ADN-class green monopropellant (LMP-103S) in a blowdown tank that S5 assumes has a diaphragm. On the plain reading of the schedule, three parts of such a module are controlled goods in Canada: the propulsion system itself (ECL 1-9.A.5 by way of 1-9.A.6.f, kept in the schedule by section 4(2)(a)), the ADN propellant (6-4.C.4.b.2, not excluded by section 5(1)(d)) and a tank specially designed for it (6-3.A.8 as modified by section 5(2)(l)). Hydrazine, MMH and MON, which appear as comparison options in S5, V2, D1 and the SpaceCDF parts library, are in the same position. L1 chapter 8 misses this, and so does the SpaceCDF export assessment. Nothing physical exists, so there is no present breach; the text and code need correcting so that the platform does not teach a rule that would mislead a real build.

Three smaller items need action now: the SpaceCDF export assessment states several wrong thresholds; three published simulator documents carry a template "CONFIDENTIAL" marking that contradicts the public-domain basis the whole platform relies on; and the CGP and export rules for future tools are not written down anywhere in the repository (this review supplies them).

The simulator's laptop-to-cloud link (HMAC-SHA256 authentication over TLS) is outside ECL Category 5 Part 2 and outside the schedule; details in §3.3.

---

## 2. How the schedule reaches a space project

The *Defence Production Act* schedule (current to 2026-11-12, last amended 2017-09-21) has five routes that matter here [DPA]:

| Schedule section | What it makes a controlled good | Relevance to C2O |
|---|---|---|
| s. 2 | US-origin ITAR defence articles (22 CFR 120.6), and non-US goods made with ITAR technical data | Only if a US part on the USML, or ITAR technical data, enters the project |
| s. 3 | Most of ECL Group 2 (munitions), with listed exclusions; 2-11.a.1 and 2-11.a.8 cover spacecraft and cryptographic equipment **for military use** | Nothing on the platform is designed for military use |
| s. 4(1) | Item 5504 except 5504.2.a.i (GNSS receivers), 5504.2.d to f (payloads, ground stations, chemiluminescent compounds) and 5504.2.i | See next row |
| s. 4(2)(a) | 5504.2.a.ii read as "propulsion and space-related equipment referred to in 1-9.A.4 to 1-9.A.11", with Note A: 1-9.A.4 is read as "Space launch vehicles". 1-9.A.5 to 1-9.A.11 are kept in full (Note B narrows only 1-9.A.6.d) | Spacecraft, buses, on-board systems, terrestrial equipment and operations simulators drop out. **Liquid rocket propulsion systems (1-9.A.5) and their components (1-9.A.6), and 1-9.A.10.c/d, stay in** |
| s. 4(2)(b), (c) | 5504.2.b and .c narrowed to software and technology for 5504.2.g (radiation-hardened microcircuits) and .h | 5504.2.g needs all five thresholds, starting at 5 × 10⁵ rad(Si) |
| s. 5 | Group 6 (MTCR) except listed items. Kept, among others: 6-3.A.8 liquid propellant tanks specially designed for 6-4.C.2.a/b, 6-4.C.4.a.1, a.3 to a.6, 6-4.C.4.b.2 or b.4 propellants; 6-4.C.2.a hydrazine (> 70 %), 6-4.C.2.b hydrazine derivatives (MMH, UDMH, HEHN …), 6-4.C.2.g DMAZ, 6-4.C.4.a.1, a.3 to a.6 (including MON), 6-4.C.4.b.2 ADN, 6-4.C.4.b.4 HNF | Propellants and tanks of chemical small-satellite propulsion |

Excluded from s. 5 and so not controlled goods: 6-4.C.3 (which includes HAN), 6-4.C.4.a.2 (N₂O₄ / NO₂), 6-4.C.4.b.1, b.3 and b.5, and 6-7 to 6-11.

"Transfer" means "to dispose of it or disclose its content in any manner" (DPA s. 37(3)). PSPC's pages say controlled goods include "the information that goes with them, such as blueprints or technical details" and that cloud providers handling technical data must register [PSPC-WHAT]. PSPC gives individual exemptions to international students, temporary workers and visitors of a registered organisation, each by certificate [PSPC-EXEMPT]. None of this arises while the platform holds no controlled goods, which is the state this review aims to keep.

PSPC's own pages do not say how published information is treated. The release comes from the instruments the schedule incorporates: 1-9.E.1 and 1-9.E.2 are "technology according to the General Technology Note", which "does not apply to technology in the public domain"; the Group 6 GTN says "controls do not apply to technology in the public domain or to basic scientific research"; 2-22 does not apply to public-domain technology; and ITAR technical data excludes public-domain information and "general scientific, mathematical, or engineering principles commonly taught in schools" [ECL-GUIDE; ITAR-120.33; ITAR-120.34]. "In the public domain" means made available without restrictions upon further dissemination; copyright does not count as a restriction [ECL-GUIDE, Definitions]. Question C4 asks PSPC to confirm this reading.

### Check of L1 chapter 8

L1 §8.3.4 reads s. 4 correctly as far as it goes (1-9.A.4 narrowed to launch vehicles, 5504.2.d to f excluded, 5504.2.g kept) and correctly concludes that a spacecraft, bus, payload or ground station is not a controlled good by virtue of 5504. It then says "Group 6 items (missile technology) are also in the schedule with exclusions (s. 5), which matters for propulsion and guidance items above MTCR thresholds", and closes in §8.7.1 and the Summary that EOSAT-1 "is not a controlled good unless it carries ITAR parts or 5504.2.g microcircuits". Two things are missing:

1. Section 4(2)(a) keeps 1-9.A.5 to 1-9.A.11. Item 1-9.A.5 is "liquid rocket propulsion systems containing any of the systems or components specified in 1-9.A.6", and 1-9.A.6.f is "propellant storage systems using the principle of capillary containment or positive expulsion (i.e., with flexible bladders)". The entry has no size or thrust threshold. A CubeSat monopropellant module whose tank has a diaphragm or a surface-tension device meets it.
2. The Group 6 items kept by s. 5 include propellant substances and tanks with no "above MTCR threshold" condition: ADN, hydrazine, MMH and MON are controlled goods as substances, and 6-3.A.8 (as modified) catches a tank specially designed for them.

L1's other conclusions hold on the sources read: the 30 mm aperture, 4 VNIR bands, 0.33 N thruster and 35.8 m CE90 geolocation keep EOSAT-1 out of USML XV(a) and XV(e); the GR712RC (300 krad(Si)) does not meet 5504.2.g; and the simulator is released by publication. L1 chapter 11 §11.2.3 says the schedule and regulations were "neither verified for this edition", which contradicts chapter 8's "read 2026-12-01" and should be brought into line.

---

## 3. Findings by area

Classes: **(a)** clearly outside controls; **(b)** possibly listed, but publication or the educational exclusion applies (stated); **(c)** needs care or a change now; **(d)** planned work that would cross a line if built a certain way.

For every item, the "kept out by" column states what keeps it outside the DPA schedule.

### 3.1 Summary table

| # | Area and evidence | Class | Kept out of the schedule by | Action |
|---|---|---|---|---|
| F1 | **EOSAT-1 propulsion**: LMP-103S/ADN monoprop, 560 cm³ blowdown tank at 22 bar (`sim/configs/eosat1/subsystems/prop.yaml`); diaphragm assumed (S5 ch 13 §13.2.3, appendix D, extension X8); S5 chs 12–16, V2, L1 ch 9/12, L2 | **c** | Today only by being published information with no hardware. If built in Canada, the module (1-9.A.5 via 1-9.A.6.f), the propellant (6-4.C.4.b.2) and the tank (6-3.A.8) would be controlled goods on the plain reading | §4.1 |
| F2 | **Propellants and thrusters in comparison tables and the parts library**: hydrazine, MMH, MON, ADN, AF-M315E/ASCENT, butane, R-236fa (S5, V2, D1, `design/configs/validation`, `spacecdf-kb/.../thrusters.yaml`: MR-103G, MR-111G, MONARC-22 hydrazine; 1N HPGP and NanoAvionics EPSS ADN) | **b** | Published catalogue information; no hardware. 6-4.C.3 (HAN) is excluded from s. 5 | Add a `cgp` field to each thruster entry (§4.3) |
| F3 | **L1 chapter 8 and chapter 11** (`books/L1-space-law-licensing-export/chapters/08_export_control.md` §8.3.4, §8.7.1, Summary; `11_university_compliance.md` §11.2.3) | **c** | n/a (text error) | Proposed edits E1–E3 (§5) |
| F4 | **SpaceCDF export assessment** (`design/packages/spacecdf-server/src/spacecdf_server/services/regulatory.py` lines ~1090–1310; `bom_generator.py` `export_control_of`) | **c** | n/a (it would give users wrong rules) | Proposed edits E4–E5 (§5) |
| F5 | **"CONFIDENTIAL — For Authorised Use Only" template headers** on `sim/configs/eosat1/manual/installation_guide.pdf`, `software_architecture.pdf`, `sim/docs/EOSAT1_Commissioning_Procedures.docx` | **c** | Content is the author's own and published; the marking is a template artefact | Remove the marking and regenerate (E6). A restrictive marking on a public document undermines the "without restriction on further dissemination" basis |
| F6 | **Simulator / MCS** (`sim/`): TM frame sync and error correction, TC formatting, procedures, planner, instructor station, used for command-sequence checks, training and rehearsal | **b** | Schedule: 1-9.A.4.f is read as launch vehicles only, so ground equipment and operations simulators for spacecraft drop out; the 1-9.D software "associated" with them follows (question C1). ECL export: 1-9.A.4.f.2 / 1-9.D.5 if "specially designed", released as public-domain software (General Software Note entry 2, which is not excepted for any category) | Keep the repository public; keep flight-specific data of real missions out (rule R1) |
| F7 | **Link security of the hosted platform** (`sim/docs/web_2026-10/LINK_DESIGN.md`; `sim/packages/smo-link/src/smo_link/{auth,channel}.py`; `deploy/gcp/README.md`) | **a** | Cat 5 Part 2 is Group 1, which is not in the schedule; 2-11.a.8 cryptographic equipment is in the schedule only "for military use" | None; rule R6 for future changes. §3.3 |
| F8 | **IAP sign-in** (`sim/packages/smo-common/src/smo_common/web/iap_jwt.py`, `tools/c2o_web/src/c2o_web/auth.py`): ES256 JWT signature verification through `cryptography` / PyJWT | **a** | Digital signature and authentication are excluded from "cryptography for data confidentiality" (1-5.A.2.a Technical Note 1.a, 1.b) | None |
| F9 | **Telecommand security teaching** (S7 ch 16): SDLS authentication-only profile, CMAC/AES-128 field lengths, a GCM profile for comparison; `analysis/ch16_sdls_overhead.py` computes frame overheads only, no cipher code | **a/b** | Authentication is outside 1-5.A.2.a; the comparison of an authenticated-encryption profile is published description of a public CCSDS standard (GTN public domain) | Rule R6: no confidentiality modes implemented in `fsw_sil`, `sclink` or the simulator |
| F10 | **Radiation-hardened parts** (S6, D4, D3): GR712RC (Frontgrade Gaisler, SE) baseline at 300 krad(Si); RTG4-class flash FPGA for the payload interface (S6 ch 10, appendix A, extension E8); UT699, RTAX, Virtex-5QV, RAD750 named in surveys | **a/b** | 5504.2.g needs all of: 5 × 10⁵ rad(Si) total dose, 5 × 10⁸ rad(Si)/s dose-rate upset, 10¹⁴ n/cm², ≤ 10⁻⁷ errors/bit/day, latch-up free. The baseline parts are below the first threshold. None is used as an ITAR baseline | Record the maker's published classification for RTG4 (US origin) before any build; rule R4 |
| F11 | **FPGA radiation design techniques** (S6 ch 11, `tools/fpga_flow`, iCE40/ECP5 open flow) | **a** | Techniques for using commercial FPGAs are not "technology for the development or production" of 5504.2.g microcircuits (the only technology s. 4(2)(c) keeps); published | Rule R4 |
| F12 | **Optical payload** (P1; `payload.yaml`): 30 mm aperture, 4 VNIR bands, 33 m GSD; thermoelectric vs mechanical cooler open (L1-DR-10). NFI example: Allied Vision Alvium 1800 C-530 VSWIR (DE), InGaAs, flagged 6A003.b.4 / ECL 1-6.A.3 in `payload_imagers.yaml` | **a/b** | Payloads are 5504.2.d, excluded from the schedule; 2-15 imaging equipment only "specially designed for military use"; US XV(a)(7)(i) needs > 0.50 m aperture, XV(e)(3) a space-qualified FPA peaking above 900 nm *of US origin* | Close L1-DR-10 with a thermoelectric cooler (XV(e)(4) covers mechanical coolers); rule R7. The InGaAs camera is an ECL Group 1 export matter for a real build, not a CGP one |
| F13 | **SAR** (P2 chs 12–13): ICEYE-class what-if at 9.65 GHz, 100 MHz bandwidth; problem 12.1 needs 150 MHz | **a/b** | Payload 5504.2.d excluded; 2-15.e only for military use. US XV(a)(8) controls radar except 1–10 GHz centre frequency with bandwidth below 300 MHz; the examples are inside that window (they fall in 9A515.a.3 if US-origin) | Rule R7: examples stay at 1–10 GHz and below 300 MHz |
| F14 | **Attitude** (S4, `aocs.yaml`, KB `star_trackers.yaml`): EOSAT-1 star tracker 6″ / 40″; KB includes Jena-Optronik ASTRO APS at 1″ (DE); control moment gyroscopes discussed in D1 ch 10 | **a/b** | Spacecraft on-board AOCS (1-9.A.4.e) dropped by Note A; star trackers are ECL 1-7.A.4 (Group 1, not in the schedule). US XV(e)(16) (≤ 1″ and ≥ 3°/s) and XV(e)(13) (all CMGs) would make a **US-origin** unit a controlled good under s. 2 | Rule R5: no US CMG or ≤ 1″ US star tracker in any baseline |
| F15 | **GNSS** (S5 ch 6, KB `gps_receivers.yaml` OEM719 flagged 7A994, sim GNSS model) | **a** | 5504.2.a.i excluded from the schedule; 1-7.A.5 (decryption, adaptive antennas) is Group 1 | Rule R8 |
| F16 | **RF payloads, spectrum monitoring and geolocation** (P2 ch 8), blind receiver and channel impairments (`sim/docs/BLIND_RECEIVER_V2.md`, `SATHACK_IMPAIRMENTS.md`) | **b** | Civil purpose; 2-11.a.6 (spectrum surveillance "for intelligence or security purposes") and 2-11.a.10 (demodulators for signals intelligence) are in the schedule only for military use. The blind receiver decodes unencrypted CCSDS frames; it has no cryptanalytic function (1-5.A.4) | Rule R8: keep the civil framing; no decryption, cryptanalysis, jamming or spoofing generators |
| F17 | **Structures** (S1, `tools/struct`, `tools/fe_bridge`) | **a** | 1-9.A.10.c (active control of spacecraft structural response) and XV(e)(5) not present; passive structures only | Rule R5 |
| F18 | **Launch** (V2): SpaceX Rideshare Payload User's Guide v11, Falcon User's Guide, Vega C User's Manual, EXOpod Nova; table of export events in L1 §8.7.4 | **a** | Public user's guides; no ICD or TAA data. Integration services on a US vehicle are ITAR defence services for the provider, not for the platform | Rule R9 |
| F19 | **Hosting and people** (`deploy/gcp/README.md`): GCP Toronto, IAP for `@c2o.live` accounts, students and partners of several nationalities, Danish partner (ORBIT NORTH) | **a** for CGP; **b** for EIPA | No controlled goods held, so "examine, possess, transfer" never arises. IAP controls who may use the service; it does not restrict dissemination of the information served, which is all on public GitHub | Question U1 on unpublished student work exchanged with Denmark (§3.4) |
| F20 | **Planned tools** (`tools/TOOL_MAP.md`, `tools/specs/T21–T25`): pcb, harness, fsw_sil, gnc_lab, fpga_flow, fe_bridge, radenv, dvbud, optpay, sclink, mfg | **d** | Outside today (none uses controlled data); each has a way to cross the line | §3.5 and CONTRIBUTOR_RULES.md |
| F21 | **Teaching text on ITAR/EAR** (D1 chs 2 and 13, L1, course facilitator notes `design/docs/course/...`, EAR99 examples in `fig_export_classification.py`) | **a** | Description of public regulations | None |
| F22 | **Third-party documents** in the repository: MIL-HDBK-217F Notice 2 is cited as Distribution Statement A (D4 SOURCES); no ITAR, EAR or proprietary markings found in copied material (main session screen and this grep) | **a** | Public release | Keep the SOURCES discipline; automated check §EXPORT_CHECK_SPEC |

### 3.2 Propulsion (F1, F2) in more detail

The relevant entries, from the January 2026 Guide [ECL-GUIDE]:

- 1-9.A.5: liquid rocket propulsion systems containing any of the systems or components in 1-9.A.6.
- 1-9.A.6.f: propellant storage systems using capillary containment or positive expulsion (flexible bladders). 1-9.A.6.g: liquid propellant injectors with orifices of 0.381 mm or smaller, specially designed for liquid rocket engines. 1-9.A.6.e: thrust chambers above 10.6 MPa.
- 1-9.A.10.d: pulsed liquid rocket engines with thrust-to-weight ≥ 1 kN/kg and response time < 30 ms. A 0.33 N thruster is three orders of magnitude below.
- 6-4.C.2.a hydrazine above 70 %; 6-4.C.2.b MMH, UDMH, HEHN and others; 6-4.C.4.a.4 MON; 6-4.C.4.b.2 ADN; 6-3.A.8 tanks specially designed for these.

EOSAT-1's module has a liquid propellant, a blowdown tank and (on S5's assumption) a diaphragm. On the plain reading it is a 1-9.A.5 system and so a controlled good under s. 4(2)(a). Using a surface-tension PMD instead (S5-DR-13 option (b)) does not help: capillary containment is in the same entry. LMP-103S is a blend of ADN with methanol, ammonia and water; the Group 6 CAS note says mixtures containing a listed chemical may carry other CAS numbers, so treating the blend as 6-4.C.4.b.2 is the cautious reading (question C3). HAN-based propellants (AF-M315E / ASCENT) are under 6-4.C.3, which s. 5(1)(d) excludes, but their tanks still need propellant management and fall under 1-9.A.6.f.

What is outside: thrusters storing their propellant as a gas (nitrogen, xenon in a plain pressure vessel), solid-propellant electric thrusters (iodine, indium FEEP) below USML XV(e)(11) (more than 300 mN **and** more than 1 500 s, or above 15 kW), and drag devices. Cold-gas systems that store butane or R-236fa as a liquid are uncertain: they use liquid storage and often a capillary device, but they are not rocket engines burning a liquid propellant (question C2).

The ordinary small-satellite class that the platform aims to stay in therefore has no liquid chemical propulsion. NFI, the design-example mission, already fits it (drag sail, no thruster).

### 3.3 The simulator link and ECL Category 5 Part 2 (F7)

What the link does (LINK_DESIGN.md §3.3, `smo_link/channel.py`): a 32-byte or longer pre-shared session secret; an HMAC-SHA256 upgrade header; a mutual challenge-response; per-direction keys derived by HMAC; a 16-byte HMAC-SHA256 tag on every frame with an implicit counter. Frames are not encrypted. Confidentiality comes only from TLS (`wss://`) between the laptop agent and Google's load balancer, provided by Python's `ssl` module (OpenSSL) on the laptop and by Google's managed certificate and TLS policy on the load balancer; the LB-to-VM hop inside the VPC is plaintext but MACed.

Against the ECL [ECL-GUIDE, Cat 5 Part 2]:

- 1-5.A.2.a controls items designed to use "cryptography for data confidentiality" with a "described security algorithm". Technical Note 1 excludes authentication, digital signature and data integrity. HMAC-SHA256 tags, challenge-response and HMAC key derivation are authentication and integrity functions, so the link protocol is outside 1-5.A.2.a.
- TLS does provide confidentiality, but C2O does not implement it: it calls the operating system's and Python's standard library, and Google provides the load balancer. Note 2.i to 1-5.A.2.a releases general-purpose computing equipment whose cryptography implements only published standards and is integral to an operating system; the libraries themselves are released by the Cryptography Note or the General Software Note. The C2O code that requests TLS is published, so it is public-domain software under entry 2 of the General Software Note, which (unlike entries 1 and 3) is not excepted for Category 5 Part 2.
- None of Group 1 is in the DPA schedule. The only cryptographic entry in the schedule is 2-11.a.8, which s. 3(2)(l) limits to equipment "for military use".

US side: published source code is not subject to the EAR (15 CFR 734.3(b)(3), 734.7(a)), and 734.7(b) keeps only publicly available encryption *object code* classified 5D002 subject to the EAR unless its source meets 742.15(b) [EAR-734.3; EAR-734.7]. C2O ships no encryption object code of its own.

Conclusion: the link is outside ECL Category 5 Part 2 and outside the schedule, and would stay outside if frame encryption were later added by switching on TLS to the VM (a standard library feature). It would need a fresh look only if someone wrote a cipher implementation into the repository or added encryption to the simulated space link.

### 3.4 People, partners and hosting (F19)

- **CGP.** Examine, possess and transfer apply only to controlled goods. With no controlled goods on the platform, foreign students, the Danish partner, US readers and Google as host need no registration, exemption or security plan. The PSPC cloud guidance would apply only if controlled technical data were stored [PSPC-WHAT].
- **Export (EIPA), which is separate from the CGP.** Note A narrows 1-9.A.4 only "for the purposes of the schedule". For export, item 5504.2.a.ii still covers spacecraft and their 1-9.E technology, for all destinations except the US, Denmark included. Published material is released. The open question is student design work kept in the hosted platform during ORBIT NORTH and shared with partners abroad before it is published. For a notional spacecraft built from published methods it is arguably not "specific information necessary for the development … of a product", and education at that level resembles the release for basic engineering principles; the university should confirm (question U1). Publishing course outputs under CC BY at the end of each term would also resolve it.
- **US.** Canadian-origin published information is not subject to the EAR (734.3(b)(3)) and is not ITAR technical data (120.33(b)). Nothing on the platform is US-origin technical data beyond public user's guides and datasheets.

### 3.5 Planned tools (F20): how each could cross a line

| Tool | Stays outside if | Would cross if |
|---|---|---|
| `pcb` (T21), `harness` (T22), `mfg` (T25) | Parts are COTS or generic, data from public datasheets; export field filled from the maker's published classification | A board uses a USML part or a part whose datasheet is released only under NDA or export restriction; the tool stores that data |
| `fsw_sil` (T23) | SIL with the simulator; telecommand authentication only, if any; PIL in an emulator | It gains real encryption on the simulated link; or the V1 HIL uses an ITAR-classified OBC or flight hardware with controlled parts |
| `gnc_lab` (T24) | Spacecraft ADCS and OD: detumble, pointing, wheel desaturation, OD | Guidance laws for missiles or interceptors; autonomous collision avoidance (USML XV(a)(10)) or proximity operations and inspection of another spacecraft (XV(a)(12)); geolocation ≤ 5 m CE90 from LEO as a design target |
| `fpga_flow` (T17) | Open flow (Yosys, nextpnr) on iCE40/ECP5; SEU budgets from public data | It bundles encrypted vendor IP or non-public radiation data of rad-hard devices |
| `fe_bridge` (T4), `struct` (T3) | Passive structures | Active vibration suppression or active structural control (1-9.A.10.c, XV(e)(5)) |
| `radenv` (T10) | Public environment models (AE8/AP8, published spectra) | Design of radiation-hardened microcircuits meeting 5504.2.g |
| `dvbud` (T9) | Sizing for gas, electric and drag-device propulsion; chemical propulsion as published comparison | Tank PMD or diaphragm design, injector orifice sizing, catalyst-bed or thrust-chamber design for liquid propulsion (1-9.A.6) |
| `optpay` (T15) | Apertures ≤ 0.35 m, VNIR or commercial SWIR, passive or thermoelectric cooling | Apertures > 0.35 m, MWIR/LWIR cooled FPAs, mechanical cryocoolers, hyperspectral design near XV(a)(7)(ii–iv) |
| `sclink` (T14) | Link budgets, CCSDS coding, published modulation | Spread spectrum with cryptographic code generation (1-5.A.2.e), anti-jam, LPI, adaptive nulling antennas |

---

## 4. Changes that remove the risk

### 4.1 Propulsion (F1): three options for the author

1. **Smallest change (recommended now).** Keep the EOSAT-1 propulsion design as published teaching material, and state in S5 ch 13, the S5 datasheet appendix, L1 §8.7.1 and the header of `prop.yaml` that the module, its ADN propellant and its tank would be controlled goods if built or held in Canada (DPA schedule s. 4(2)(a), s. 5), so that no lab or capstone team buys or builds one without registration. The published text itself stays outside the schedule.
2. **Goal-complete change (recommended as a series decision).** Move the EOSAT-1 baseline to propulsion outside the schedule: a solid-propellant electric thruster (iodine or indium FEEP, both already in the parts library) below XV(e)(11), or remove the thruster and meet the five-year disposal rule with a drag device as NFI does. A gas-stored cold-gas system is outside but cannot carry the 64.1 m/s budget in 1U (about 1.2 kg of nitrogen at Isp near 65 s). This changes S5 chs 9–16, L1 chs 9 and 12, L2, V2 and the simulator's propulsion model, so it is a ruling for the author, with dV, power and schedule consequences that S5 owns.
3. **Keep monopropellant as a real-build option** and accept CGP registration if built. This does not meet the stated goal.

### 4.2 Corrections

The proposed text edits are listed in §5. None has been applied.

### 4.3 Parts library

Add to each `spacecdf-kb` component a `cgp` field (`not_listed`, `controlled_good` with schedule section and ECL item, or `to_verify`) next to the existing `export_control`. Thrusters: hydrazine, MMH, MON and ADN entries `controlled_good (s.5: 6-4.C.x; s.4(2)(a): 1-9.A.5/1-9.A.6.f if liquid with propellant management)`; HAN entries `controlled_good (s.4(2)(a), tank)`; xenon, nitrogen, iodine, indium `not_listed` subject to XV(e)(11) for US-origin units. The HPGP-01 entry lists "nitrogen" as its propellant, which looks wrong for an HPGP product and should be checked.

---

## 5. Proposed edits (not applied; this review writes only in `docs/compliance/`)

| ID | File | Edit |
|---|---|---|
| E1 | `books/L1-space-law-licensing-export/chapters/08_export_control.md` §8.3.4 | After "Item 5504.2.g, radiation-hardened microcircuits, remains a controlled good", add that s. 4(2)(a) keeps 1-9.A.5 to 1-9.A.11 (liquid, solid and hybrid rocket propulsion and their components, including 1-9.A.6.f propellant storage with capillary containment or positive expulsion), and that s. 5 keeps Group 6 propellant substances (6-4.C.2.a, b, g; 6-4.C.4.a.1, a.3 to a.6; 6-4.C.4.b.2, b.4) and 6-3.A.8 tanks. Replace "which matters for propulsion and guidance items above MTCR thresholds" with the specific items |
| E2 | same file, §8.7.1 "Classification, Canadian export view", Table 8.1, Summary, answer 8.1(e) and 8.5 | Add rows for the propellant (ADN, 6-4.C.4.b.2), the tank (6-3.A.8; 1-9.A.6.f) and the module (1-9.A.5); change the conclusion to "EOSAT-1 as specified would contain controlled goods in its propulsion module; the rest of the spacecraft is not a controlled good unless it carries ITAR parts or 5504.2.g microcircuits". Add a design-review finding (L1-DR-xx) pointing to §4.1 options |
| E3 | `.../11_university_compliance.md` §11.2.3 | Replace "neither of which was verified for this edition" with the reading in chapter 8 and the date; add that register item C-04's written determination should cite this review |
| E4 | `design/packages/spacecdf-server/src/spacecdf_server/services/regulatory.py` (export assessment) | Remove "Satellite systems are controlled goods under Canadian regulations … Item 5504" (wrong after Note A); replace the GSD thresholds (< 0.5 m "USML XV", < 2 m "EAR 6A002/9A515") with the aperture thresholds (> 0.50 m XV(a)(7)(i); > 0.35 m 9A515.a.1) and band rules; remove "Canadian Controlled Goods List, Group 6" for imaging; correct "ECL Group 5, Category 5-A.2" to "ECL Group 1, Category 5 Part 2 (1-5.A.2)" and exempt authentication-only schemes; replace "Isp > 250 s → MTCR" with a CGP propulsion check (liquid propellant with propellant management → 1-9.A.5; propellant in 6-4.C.2.a/b/g or 6-4.C.4.a.1, a.3–a.6, b.2, b.4 → controlled good); add a 5504.2.g check on parts' TID and an ITAR (USML) origin check that says "controlled good under DPA s. 2"; rename "Controlled Goods Directorate" to "Controlled Goods Program (PSPC)"; reword "Any satellite launching from US soil must comply with EAR regardless of nationality" to the L1 §8.7.4 reading |
| E5 | `.../services/bom_generator.py` `EXPORT_RULES` | Add rules EC-CGP-PROP, EC-CGP-PROPELLANT, EC-CGP-5504G, EC-CGP-ITAR; read the new `cgp` field (§4.3) |
| E6 | `sim/configs/eosat1/manual/installation_guide.pdf`, `software_architecture.pdf`, `sim/docs/EOSAT1_Commissioning_Procedures.docx` and their generators | Remove "Classification: CONFIDENTIAL — For Authorised Use Only"; replace with the licence line used elsewhere (GPL-3.0 / CC BY 4.0) |
| E7 | `books/S5-.../chapters/13_chemical_propulsion_systems.md` §13.2.3 and appendix D; `sim/configs/eosat1/subsystems/prop.yaml` header | Add the controlled-goods note of §4.1 option 1 |
| E8 | `books/P1-...` and `payload.yaml` | Close L1-DR-10 by specifying a thermoelectric cooler |
| E9 | `books/S6-.../chapters/10_fpga_technology.md`, appendix A | Record that the RTG4-class baseline is a class, US-origin, below 5504.2.g, and that the maker's published ECCN is to be recorded before procurement |
| E10 | `README.md` (root) | Link to `docs/compliance/CONTRIBUTOR_RULES.md` and state that every file in the repository is published without restriction on further dissemination |

---

## 6. Questions

### For the Controlled Goods Program (PSPC)

- **C1.** Under schedule s. 4(2)(a), Note A reads 1-9.A.4 as "Space launch vehicles". Please confirm that spacecraft, their on-board equipment, terrestrial TT&C equipment and operations simulators (1-9.A.4.b to f), and the 1-9.D.5 software and 1-9.E technology associated with them, are therefore not controlled goods.
- **C2.** Is a small-satellite liquid monopropellant module whose tank uses a diaphragm or a surface-tension device a controlled good under s. 4(2)(a) through 1-9.A.5 and 1-9.A.6.f? Is a cold-gas system that stores butane or R-236fa as a liquid a "liquid rocket propulsion system" for this purpose?
- **C3.** Is LMP-103S (an ADN blend) a controlled good under 6-4.C.4.b.2, and a tank designed for it a controlled good under 6-3.A.8? Please confirm that HAN-based propellants are outside s. 5 (6-4.C.3 excluded).
- **C4.** Please confirm that technology and software "in the public domain" as the ECL Guide defines it (here: open repositories under GPL-3.0, MIT and CC BY 4.0) are not controlled goods under the schedule, through the General Technology Note in 1-9.E, the Group 6 General Technology Note, the note to 2-22, and 22 CFR 120.33(b) for s. 2.
- **C5.** Does unpublished design data produced by students on a hosted teaching platform for a notional spacecraft (no hardware, built from published methods) become a controlled good if it describes a propulsion module of the kind in C2?

### For the University of Ottawa export control office (and, through it, GAC if needed)

- **U1.** In ORBIT NORTH, student teams in Ottawa and Denmark share design work for a notional spacecraft on the hosted platform before it is published. Is that work "technology" under 1-9.E.1 or 5504.2.a.ii (5504 applies to Denmark), or is it released as education in published engineering principles? Would publishing course outputs under CC BY at the end of each term be enough, or should the university ask GAC for an advisory opinion?
- **U2.** Is the open simulator "specially designed" under 1-9.A.4.f.2 / 1-9.D.5 (L1 §8.7.3), and does publication under GPL-3.0 on public GitHub suffice for the General Software Note release?
- **U3.** The hosted instance (c2o.live, GCP Toronto) restricts sign-in to `@c2o.live` accounts but serves only published code and data. Please confirm that access by foreign nationals in Canada and abroad is not a transfer of controlled technology.
- **U4.** Please confirm that publishing source code that calls standard TLS and HMAC libraries needs no Canadian permit or US notification.
- **U5.** Will the university issue the written CGP non-registration determination that L1 register item C-04 calls for, using this review as evidence?
- **U6.** For any real build that follows the NFI example, the InGaAs SWIR camera (ECL 1-6.A.3 if confirmed) would be exported to a US launch site: does the GAC handbook's Section D.5 require a permit for that shipment?

---

## 7. Sources

All read on 2026-12-04 unless stated.

| Key | Source | URL | Version noted |
|---|---|---|---|
| DPA | *Defence Production Act*, R.S.C. 1985, c. D-1, Schedule (s. 35), and ss. 35–37 | https://laws-lois.justice.gc.ca/eng/acts/D-1/FullText.html | Current to 2026-11-12; last amended 2017-09-21 |
| ECL-GUIDE | *A Guide to Canada's Export Control List – January 2026* (General Technology Note, General Software Note, Cat 5 Part 2 incl. Cryptography Note and Technical Notes, 1-9.A.4 to 1-9.A.12, 1-9.D, 1-9.E, item 5504, item 5505, Group 6 notes and 6-4.C, 2-22 note, Definitions) | https://www.international.gc.ca/trade-commerce/assets/pdfs/guides/export-control-list-guide-2026-eng.pdf | In force 2026-05-01 |
| ECL-BG | GAC, Backgrounder: Amendment to A Guide to Canada's Export Control List | https://www.international.gc.ca/trade-commerce/controls-controles/ecl-lec/backgrounder-document-information-2026.aspx?lang=eng | Page modified 2026-03-30 |
| PSPC-WHAT | PSPC, What are controlled goods | https://www.canada.ca/en/public-services-procurement/services/industrial-security/controlled-goods/what-are-controlled-goods.html | Modified 2026-11-26 |
| PSPC-EXEMPT | PSPC, Exemptions … in the Controlled Goods Program | https://www.canada.ca/en/public-services-procurement/services/industrial-security/controlled-goods/about-program/program-registration-exemptions.html | Modified 2026-11-26 |
| PSPC-ID | PSPC, Identifying controlled goods | https://www.canada.ca/en/public-services-procurement/services/industrial-security/controlled-goods/identify.html | Modified 2026-11-26 |
| PSPC-SG | PSPC, Guide to the Schedule: introduction; items controlled domestically | https://www.canada.ca/en/public-services-procurement/services/industrial-security/controlled-goods/what-are-controlled-goods/guide-schedule-defence-production-act/introduction.html | Modified 2025-09-24 |
| ITAR-120.33 | 22 CFR 120.33 Technical data (eCFR) | https://www.ecfr.gov/current/title-22/chapter-I/subchapter-M/part-120/subpart-C/section-120.33 | Up to date as of 2026-08-13 |
| ITAR-120.34 | 22 CFR 120.34 Public domain, incl. (a)(8) fundamental research | https://www.ecfr.gov/current/title-22/chapter-I/subchapter-M/part-120/subpart-C/section-120.34 | Up to date as of 2026-10-22 |
| USML-XV | 22 CFR 121.1 Category XV (a)(7), (a)(8), (e) (Cornell LII copy) | https://www.law.cornell.edu/cfr/text/22/121.1 | Shows amendment 91 FR 55462 of 2026-08-28 |
| EAR-734.3 | 15 CFR 734.3(b)(3) | https://www.ecfr.gov/current/title-15/subtitle-B/chapter-VII/subchapter-C/part-734/section-734.3 | Up to date as of 2026-10-23 |
| EAR-734.7 | 15 CFR 734.7 Published | https://www.ecfr.gov/current/title-15/subtitle-B/chapter-VII/subchapter-C/part-734/section-734.7 | Up to date as of 2026-08-13 |
| L1 | Book L1, chapter 8 and chapter 11 (secondary; checked against the above) | `books/L1-space-law-licensing-export/chapters/` | Dated 2026-12-01 |

Not read in this pass, and so not relied on: the *Controlled Goods Regulations* (SOR/2001-32) themselves (their exemptions are taken from PSPC's summary page); 15 CFR 734.8 (fundamental research; ecfr.gov refused the fetch) and 742.15(b); ECCNs 9A515 and 9E515 (taken from L1 §8.4.2); PSPC's guidance on cloud solutions for controlled goods data (found, not read); GAC's *Export and brokering controls handbook* Section D.5.

## 8. Uncertainty

- The propulsion finding rests on the plain wording of schedule s. 4(2)(a) and s. 5 and ECL 1-9.A.5/1-9.A.6.f. No PSPC guidance found addresses small-satellite propulsion directly. C2 and C3 ask.
- Whether "associated software … and technology" in s. 4(2)(a) follows the narrowed 1-9.A.4 is a reading, not a stated rule (C1).
- The public-domain release under the schedule is inferred from the incorporated notes; PSPC's pages are silent on it (C4).
- Part classifications in the parts library (ECCNs, origins) come from earlier research briefs marked "verify"; this review did not re-check them.
- Lists change every year. The ECL Guide is amended annually and can now change 30 days after GAC publishes an alignment with the regimes (ECL-BG). Re-run this screening when a new Guide comes into force, when the USML Category XV or 9A515 changes, and before any hardware is bought.
