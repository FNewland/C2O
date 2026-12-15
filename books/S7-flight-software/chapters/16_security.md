# Chapter 16 — Security Basics

EOSAT-1's telecommands are protected against noise by a BCH code and a CRC, and against loss and reordering by COP-1. Nothing in the configuration protects them against someone who builds a ground station, points it at the spacecraft and sends a well-formed telecommand. The EOSAT-1 manual says that critical commands "require a command authentication code" but defines no mechanism (`manual/04_obdh.md` §4.2). This chapter supplies one. It builds a threat model for a small spacecraft from the CCSDS threat catalogue, explains the Space Data Link Security protocol (SDLS) and specifies telecommand authentication for EOSAT-1, computes what authentication costs in uplink time and frame space, and places security in the software life cycle: requirements, keys, secure boot and recovery. The last worked example asks the question every small mission must answer when it adds authentication: what happens if the keys are lost, and does the escape route leave the door open?

Security engineering is a discipline of its own, and this chapter teaches the part an on-board software engineer must own. The cryptographic algorithms themselves, key generation and the security of the ground segment belong to specialists and to the mission's security plan.

## Learning outcomes

By the end of this chapter you will be able to:

1. Build a threat model for a small spacecraft from CCSDS 350.1-G-3: assets, threat sources, threats, vulnerabilities and mitigations, with every telecommand path covered.
2. Explain the SDLS services (authentication, encryption, authenticated encryption), the security header and trailer, security associations and anti-replay, and specify telecommand authentication for EOSAT-1.
3. Compute the bandwidth and uplink-time cost of SDLS on commanding and check frame limits.
4. Place security requirements in the life cycle following ECSS-E-ST-80C, including key management, secure boot and recovery when keys are lost.

---

## 16.1 Why small spacecraft need security

The space link is a radio channel that anyone with the right equipment can receive and transmit on. Telemetry can be received by anyone in the footprint with a suitable antenna; a telecommand that matches the spacecraft's frequency, modulation, spacecraft identifier and frame format will be accepted by a decoder that checks only its error-control fields. For decades many missions relied on obscurity: few people had the equipment, and fewer knew the formats. That protection has gone. Software-defined radios cost less than a laptop, open-source ground-station software and networks are widespread, and CubeSat formats are often published, as EOSAT-1's are in this book.

The consequences of an unprotected uplink range from nuisance to loss: an attacker can switch off the transmitter, command an attitude that points the radiators at the Sun, fire the thruster, erase the stores, load a memory patch, or simply occupy the uplink so the operators cannot. CCSDS 350.1-G-3 catalogues the threats against space missions and the agents behind them, from hackers and criminals to insiders, foreign intelligence services and structural causes such as software failures, and it recommends that each mission carry out its own threat assessment [CCSDS-350.1]. ECSS-E-ST-80C makes security an engineering concern across the whole life cycle of a space system, from requirements to disposal [ECSS-E-80].

Security also interacts with safety, often in tension. Authentication adds delay and a new way for a valid command to be rejected; encryption hides telemetry from the people trying to diagnose a fault; secure boot can refuse to start a spacecraft whose image is fine but whose signature check has failed. The design must resolve those tensions explicitly, and section 16.5 does so for EOSAT-1's recovery path.

---

## 16.2 Threats and the threat model

### 16.2.1 The CCSDS threat catalogue

CCSDS 350.1-G-3 lists eleven threats in its catalogue (§3.4): data modification, ground system loss, interception of data, jamming, denial of service, masquerade, replay, software threats, unauthorised access, tainted hardware components, and supply-chain threats [CCSDS-350.1]. It groups threat agents into adversarial (hackers, criminals, competitors, activists, foreign intelligence services), insider (dishonest or disgruntled staff, trusted partners, inadvertent actions), environmental (space weather, debris, disasters, outages) and structural (software and hardware failures). Its threat-assessment process has five steps: characterise the system and value its assets; identify threat sources and events; assess the likelihood of each; identify the vulnerabilities each could exploit; and decide whether each is countered technically or by policy, documenting the residual risk [CCSDS-350.1].

The STRIDE mnemonic used in software security (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege) is a convenient checklist to apply per interface, and it maps onto the CCSDS catalogue: spoofing to masquerade, tampering to data modification, information disclosure to interception, and so on.

### 16.2.2 Worked example WE16.1: a threat model for EOSAT-1

**Inputs.**
- Assets: the spacecraft and its consumables (propellant, battery energy, the one-shot antenna deployment); the commanding capability; the on-board software images and tables; the mission data; the ground segment (mission control system, five stations, key store, archive); the build chain that produces images and the database.
- Telecommand paths: the application virtual channel for real-time and time-tagged commands; the memory-load path for patches and images (S6, Chapter 11); the procedure and rule paths (S18 OBCPs, S19 rules); the boot-loader channel with its restricted command set; and the ground software and build chain that produce what is sent.
- Threat catalogue and process: CCSDS 350.1-G-3 §3.4 and §4 [CCSDS-350.1].
- Attacker profile assumed for EOSAT-1 [ASSUMPTION]: a capable individual or small group with a software-defined radio, a steerable antenna and the published formats; no access to the operations centre; no ability to break standard cryptography.

**Method.** For each path, apply the catalogue's threats, rate the consequence, and assign mitigations; check that every path has at least one mitigation (`analysis/ch16_threats.py`).

**Result.** Table 16.1.

**Table 16.1** — Threat model for EOSAT-1 (summary). Consequence: H loss of spacecraft or mission, M loss of service or data, L nuisance.

| Path or asset | Threats (CCSDS 350.1-G-3 §3.4) | Consequence | Mitigations |
|---|---|---|---|
| Application VC, real-time TC | masquerade, replay, data modification | H | SDLS authentication with anti-replay (section 16.4); S1 reports reveal unexpected commands; operators monitor `tc_rx`, `tc_acc`, `tc_rej` |
| Application VC, time-tagged TC (S11) | masquerade, replay of a recorded insert | H | authentication at uplink; TC[11,17] schedule report checked against the plan each pass |
| S6 memory load, image upload | masquerade, data modification, software threats | H | authentication; TC[6,9] check against the ground reference; image hash checked before boot (section 16.5); load and activation as separate critical commands |
| S18/S19 procedures and rules | masquerade, data modification | H | authentication; report-all definitions compared with the ground database each day |
| Boot-loader channel | masquerade, replay, denial of service | M to H | restricted command set; beacon shows `sw_image` and `reboot_count`; narrowing proposed in WE16.3 |
| RF link | jamming, interception of data, traffic analysis | M | jamming is a frequency-coordination and operations matter; telemetry interception accepted by policy (no confidential data on EOSAT-1) |
| Ground software, key store | unauthorised access, ground system loss | H | access control, key store separated from the MCS network, two-person rule for critical commands and key operations |
| Build chain | supply chain, tainted hardware, software threats | H | signed releases, reproducible builds, ground reference copy of every image (Chapter 11) |

*[Source: threat names and process from CCSDS-350.1; paths from Chapters 5, 6, 8, 11; analysis/ch16_threats.py.]*

**Check.** All eight paths in the analysis have at least one mitigation; the boot-loader channel is the only path whose principal mitigation is a restriction rather than a cryptographic check, which WE16.3 examines.

Figure 16.1 draws the same model as trust boundaries and threat paths.

![Figure 16.1](figures/out/fig_s7_16_1_threats.png)

**Figure 16.1** — EOSAT-1 threat model: ground and space segment boundaries, the RF link between them, and the threats of the CCSDS 350.1-G-3 catalogue on each path. The boot-loader channel (orange) is the one telecommand path without authentication.

---

## 16.3 Space Data Link Security

### 16.3.1 Services

The Space Data Link Security protocol, CCSDS 355.0-B-2, adds security at the data link layer, inside the TC, TM, AOS and USLP transfer frames [CCSDS-355]. It offers three services: authentication, which proves that a frame came from a holder of the key and was not modified; encryption, which hides the frame data; and authenticated encryption, which does both. Authentication is what protects commanding; encryption protects confidentiality, which matters for missions with sensitive data and rarely for a science or Earth-observation CubeSat's telemetry.

Working at the link layer has a practical advantage for the on-board software: the security check sits in the TC path before any packet reaches the dispatcher, so every service, every command and every future command is covered by one mechanism, and the dispatcher itself needs no change.

### 16.3.2 Security header and trailer

SDLS inserts a security header after the transfer frame primary header (and, for TC, after the segment header when one is used) and appends a security trailer after the frame data, before the frame error control field [CCSDS-355]. Table 16.2 lists the fields.

**Table 16.2** — SDLS security header and trailer fields (CCSDS 355.0-B-2 §4.1 and table 6-1).

| Field | Length | Purpose |
|---|---|---|
| Security parameter index (SPI) | 16 bits, mandatory | selects the security association: algorithm, key, field lengths; values 0 and 65 535 reserved |
| Initialisation vector (IV) | 0 to 32 octets | input to the cipher mode where the algorithm needs one |
| Sequence number (SN) | 0, or 2 to 8 octets | anti-replay counter; zero length when the IV serves as the sequence number |
| Pad length | 0, or 1 to 2 octets | number of fill octets added for a block cipher |
| Message authentication code (MAC), in the trailer | 8 to 64 octets | proves origin and integrity; present when authentication or authenticated encryption is used |

*[Source: CCSDS-355 §4.1.1, §4.1.2 and table 6-1; the security header is at most 64 octets.]*

The lengths are not carried in the frame. They are **managed parameters**: properties of a security association agreed in advance and held on both ends, constant for a given mission [CCSDS-355]. A security association binds an SPI to an algorithm, a key, the field lengths, the sequence-number window and the virtual channel; for TC, each association is tied to one virtual channel only. The standard protects the MAP and virtual-channel packet and access services of TC, and leaves COP management (the control commands of COP-1), virtual channel frame and master channel frame services unprotected [CCSDS-355].

For TC the MAC covers the frame primary header, the segment header if present, the security header and the frame data, so an attacker cannot change the spacecraft identifier, the virtual channel or the frame sequence number without invalidating the MAC.

### 16.3.3 Anti-replay

A valid frame recorded by an attacker would pass the MAC check if sent again. The sequence number defeats this. The sender increments it for each frame in the association; the receiver stores the last accepted value and discards any frame whose sequence number is lower than or equal to it, or larger than it by more than the window, a fixed positive value held in the association [CCSDS-355]. A frame outside the window does not update the stored value.

The window must be large enough to tolerate frames lost on the uplink: if $W$ is the window, a run of up to $W-1$ lost frames is tolerated, and the next frame still falls inside it. It must be small enough that an attacker cannot use frames recorded but never received by the spacecraft, for example frames sent during a pass the spacecraft missed, which carry sequence numbers inside the window. CCSDS leaves the interpretation of sequence-number roll-over to the mission [CCSDS-355]; with a 4-octet field EOSAT-1 does not roll over in its lifetime (section 16.4).

COP-1 needs care. In its sequence-controlled mode, FOP-1 on the ground retransmits frames that FARM-1 on board has not acknowledged (Chapter 5). If the security check accepted the first copy of a frame and FARM-1 then accepted it too, a retransmitted copy carries a sequence number already used and is discarded by the anti-replay check, which is harmless. If the first copy passed the security check but was lost before FARM-1 processed it, the retransmission would be wrongly discarded and FOP-1 would keep retransmitting it. The order in which the security check and FARM-1 process a frame, and which of them advances which counter, is therefore a design decision for the TC decoder, recorded in its specification and tested with injected losses in the software-in-the-loop configuration of Chapter 15.

---

## 16.4 Securing commanding on EOSAT-1

Extension E-8 proposed SDLS authentication on the TC frames of the operational virtual channel, no encryption of TC or TM, and an unauthenticated boot-loader channel with its existing restricted command set. This section fixes the field lengths E-8 left open.

**Table 16.3** — EOSAT-1 SDLS profile for telecommand authentication [EXTENSION, E-8].

| Managed parameter | EOSAT-1 value | Basis |
|---|---|---|
| Service | authentication only, application TC virtual channel | E-8; confidentiality of commands is not required |
| SPI | 2 octets (fixed by the standard) | CCSDS 355.0-B-2 |
| IV | 0 octets | not needed by a MAC-only algorithm |
| Sequence number | 4 octets | inside the 2–8 octet range; no roll-over in the mission (below) |
| Pad length | 0 octets | no encryption, so no padding |
| MAC | 16 octets | full tag of a 128-bit block-cipher MAC; inside the 8–64 octet range |
| Security octets per frame | 22 | sum of the above |
| Anti-replay window | 8 frames [ASSUMPTION] | tolerates 7 consecutive lost frames |
| Keys | two operational keys (active, standby) and one master key for key change, in protected non-volatile memory | section 16.5 |

Figure 16.2 shows a MEM_LOAD frame with these fields.

![Figure 16.2](figures/out/fig_s7_16_2_sdls.png)

**Figure 16.2** — A MEM_LOAD TC transfer frame with the EOSAT-1 SDLS profile: frame header, SPI and sequence number in the security header, the 528-octet TC packet, the 16-octet MAC and the FECF, 557 octets in all. Field widths are not to scale.

*[Source: CCSDS-232, CCSDS-355; analysis/ch16_sdls_overhead.json; figures/scripts/fig_s7_16_2_sdls.py]*

The choice of algorithm is left to the mission's security plan and to the CCSDS recommendation on cryptographic algorithms (CCSDS 352.0-B), which was not available for verification for this edition; the field lengths above suit a 128-bit block-cipher MAC such as CMAC with AES-128. An alternative authenticated-encryption profile with a 12-octet IV serving as the sequence number and a 16-octet MAC is shown for comparison in WE16.2.

### 16.4.1 Worked example WE16.2: the cost of authentication

**Inputs.**
- Profile of Table 16.3: 22 security octets per frame; comparison profile 30 octets (SPI 2, IV 12, MAC 16).
- TC frame: 5-octet header, 2-octet FECF, maximum 1 024 octets (CCSDS 232.0-B-4 [CCSDS-232]); no segment header, as in NUMBERS H4b.
- CLTU: 2-octet start sequence, 8-octet codeblocks carrying 7 octets, 8-octet tail [CCSDS-231].
- TC packet: 6-octet primary header, 3-octet secondary header, 2-octet error control (EOSAT-1 tailoring, Appendix B).
- Uplink rate 4 000 bit/s (`subsystems/ttc.yaml`); full-image upload of 524 288 octets in 1 024 MEM_LOADs of 512 octets with 5 octets of memory identifier and address (NUMBERS H4a–H4c).

**Method.** Frame length $F = 5 + S + P + 2$ for a packet of $P$ octets and $S$ security octets; CLTU length $2 + 8\lceil F/7 \rceil + 8$; upload time $N \times 8 \times \mathrm{CLTU}/R$ (`analysis/ch16_sdls_overhead.py`).

**Results.** Table 16.4.

**Table 16.4** — SDLS overhead on EOSAT-1 commanding (`analysis/ch16_sdls_overhead.json`).

| Case | Plain | Authentication (22 octets) | Authenticated encryption (30 octets) |
|---|---|---|---|
| MEM_LOAD frame length (octets) | 535 | 557 | 565 |
| MEM_LOAD CLTU (octets) | 626 | 650 | 658 |
| Full image upload (s) | 1 282.0 | 1 331.2 (+3.8 %) | 1 347.6 (+5.1 %) |
| Full image upload (passes of 570 s, the longest pass) | 2.25 | 2.34 | 2.36 |
| TC[17,1], no application data: CLTU (octets) | 34 | 58 (+70.6 %) | 66 (+94.1 %) |
| S8 function with 2 octets of arguments: CLTU (octets) | 34 | 66 (+94.1 %) | 74 (+117.6 %) |
| Largest memory load in one frame (octets) | 1 001 | 979 | 971 |

*[Source: analysis/ch16_sdls_overhead.py, run 2026-12-01. The plain largest load is 1 024 − 5 − 2 − 6 − 3 − 2 − 5.]*

Every authenticated frame stays well inside the 1 024-octet limit, so the 512-octet MEM_LOAD of Chapter 11 needs no change. The cost lands unevenly. For the image upload, dominated by long frames, authentication adds 3.8 % to the uplink time. For short commands the 22 octets nearly double the CLTU: a TC[17,1] grows from 34 to 58 octets, and an S8 function with two argument octets from 34 to 66, because the extra octets push the frame across a codeblock boundary. A day of 200 short commands gains 9.6 s of uplink time, 1.7 % of the longest pass, 570 s (problem 16.5).

The protection bought is large. A forger without the key who sends random 16-octet MACs succeeds with probability $2^{-128} = 10^{-38.5}$ per attempt; filling a whole 570 s pass, the longest EOSAT-1 has (Chapter 11), with the shortest authenticated CLTUs gives about 4 914 attempts, a probability of $10^{-34.8}$ per pass. A 4-octet sequence number at 10 000 frames a day lasts 1 176 years before rolling over.

**Sanity checks.** The plain upload time reproduces NUMBERS H4c (1 282 s). The increase for the image, 24 octets more CLTU per 626, is 3.8 %, consistent with the 22 security octets plus the codeblock rounding (557 needs 80 codeblocks against 77 for 535). The forgery probability per attempt is the limiting case of a perfect MAC; truncating the MAC to its 8-octet minimum would give $2^{-64} = 10^{-19.3}$ per attempt, still far beyond any number of attempts the link allows.

### 16.4.2 Where the check runs

The security check can run in the FPGA's TC decoder (extension E-1) or in the processor's TC software. In the FPGA, the MAC is computed over the frame as its octets arrive from the BCH decoder, and only authenticated frames reach the processor, so a flood of forged frames costs the processor nothing and the software never handles unauthenticated data. The key then lives in the FPGA's registers or in memory only the FPGA can read, and a key change is a register write that the FPGA itself must authenticate. In the processor, the check is a function of the TC software between frame extraction and FARM-1: it is easier to change after launch (Chapter 11), easier to test in software-in-the-loop (Chapter 15), and costs processor time per frame. At 4 kbit/s the uplink delivers one maximum-length frame (a 1 186-octet CLTU) every 2.37 s (Chapter 5), so the processing load of a block-cipher MAC is negligible either way.

For EOSAT-1 the volume places the check in the processor, as a category B component of the TC path (Chapter 2), with the key region protected by the memory map; the FPGA keeps its role of BCH decoding and frame extraction. The reason is maintainability: an error in a cryptographic implementation in logic could only be removed by reprogramming the FPGA in flight, which EOSAT-1's design does not support, while software can be patched. Open frameworks already provide the building blocks: the F Prime component library includes CCSDS framing and deframing components and an SDLS component [FPRIME-UM]. Reusing such a component brings the reuse assessment of Chapter 2 (ECSS-Q-HB-80-01A) with it, applied at category B.

---

## 16.5 Keys, boot and recovery

### 16.5.1 Keys

Authentication is only as strong as the secrecy of the keys and the procedures that handle them. For EOSAT-1:

- **Storage.** Keys are loaded before launch into protected non-volatile memory on both OBCs, readable only by the TC decoder's security function and never by telemetry, memory dump (S6 must refuse the key region) or diagnostics. The memory map of Chapter 10 gains a region with no read or write access from S6.
- **Change.** An operational key is replaced by a key-change command authenticated with the master key, which itself is never used for routine commanding. Two operational keys, active and standby, allow a change to be verified before the old key is retired. CCSDS publishes extended procedures for key management alongside SDLS, which a mission adopting SDLS should consult; they are outside this edition's verified sources.
- **Ground.** The key store is separate from the mission control system's general network; key operations follow a two-person rule; and the procedure for compromise (suspected key leak) is written and rehearsed before launch.

### 16.5.2 Secure boot

The image management of Chapter 11 (extension E-7) checks a CRC-32 over each application image before booting it. A CRC detects corruption; it does not detect a deliberate modification, since anyone can recompute it. Secure boot replaces or supplements the CRC with a cryptographic check: a hash of the image compared with a value in protected memory, or a signature verified with a public key in the boot PROM. Combined with authenticated uploads, this closes the path in which a malicious image, introduced on the ground or in the build chain, is uploaded and booted. It also adds a way for the spacecraft to refuse a good image if the stored hash or key is corrupted, so the boot loader must keep a fallback: the other image, then the boot loader itself, which never depends on the check.

### 16.5.3 Worked example WE16.3: recovery when keys are lost, and the boot-loader channel

**The question.** If the operational and master keys on board become unusable, by an upset in the key region, a failed key change or a software defect, every authenticated command will be rejected and the spacecraft cannot be commanded. E-8 keeps the boot-loader channel unauthenticated for exactly this case: after a reboot into the boot loader, the restricted command set is accepted without a MAC, and the ground can reload keys or boot a recovery image. The question is what that escape route lets an attacker do.

**Inputs.**
- The boot-loader command allowlist as implemented in the simulator engine (the `in_bootloader` acceptance gate): TC[17,1]; TC[9,128]; TC[3,1], [3,3], [3,5], [3,6] and [3,27] for the beacon SID 11; TC[20,1] and TC[20,3]; and S8 functions 19 and 20 (power line on and off), 52 to 57 (reboot, switch unit, select bus, boot application, boot inhibit, clear reboot count), 61 (diagnostic), 66 and 67 (transmitter amplifier on and off), 69 (deploy antenna) and 120 (mission phase). The manual lists the same set (`manual/04_obdh.md` §3.2).
- The attacker profile of WE16.1.

**Method.** Classify each of the 22 entries by what a spoofer could achieve with it: no consequence ("read"), loss of downlink, commanding or the application ("denial"), corruption of state the ground relies on ("integrity"), expenditure of power or radiation ("resource"), or an irreversible change (`analysis/ch16_threats.py`).

**Result.** Of the 22 entries, 7 have no harmful use, 8 allow denial of service, 4 allow integrity attacks, 2 spend resources and 1 is irreversible.

**Table 16.5** — Harmful uses of the unauthenticated boot-loader command set.

| Class | Count | Commands | What a spoofer could do |
|---|---|---|---|
| Denial | 8 | power line off, reboot, switch unit, select bus, boot inhibit, amplifier off, HK delete and disable for SID 11 | silence the transmitter or the beacon; keep the OBC in the boot loader indefinitely; switch to the cold spare or to a failed bus |
| Integrity | 4 | set time, parameter set, clear reboot count, mission phase | corrupt parameters, hide the evidence of resets |
| Resource | 2 | power line on, amplifier on | drain the battery; radiate outside the licensed schedule |
| Irreversible | 1 | deploy antenna | trigger the one-shot deployment at a time of the attacker's choosing |
| No harmful use | 7 | connection test, HK create, enable and one-shot report for SID 11, parameter get, boot application, diagnostic | none of consequence |

*[Source: analysis/ch16_threats.py, run 2026-12-01; allowlist from the simulator engine and manual §3.2.]*

Through this channel an attacker cannot reach the application's commands, and while the application runs a reboot needs an authenticated command. The real exposure is narrower and still serious: once the OBC is in the boot loader for any reason (a watchdog reset, a single-event effect, a commanded reboot during recovery), a spoofer can keep it there with OBC_BOOT_INHIBIT, switch off the transmitter, and spend the battery, all without a key.

**Sanity check.** The counts sum to 22, the number of distinct service-subtype and function entries in the engine's allowlist; the five entries of the narrow set below are all in the "no harmful use" class.

**Design-review finding S7-DR-31.** *Extension E-8 leaves the boot-loader channel unauthenticated with a command set of which 15 of 22 entries can be used to deny service, corrupt state, spend resources or make an irreversible change.* Options: (a) narrow the unauthenticated set to the five entries with no harmful use (connection test, one-shot beacon report, parameter get, diagnostic, boot application) and require authentication with a separate boot-loader key, held in the boot PROM and independent of the operational keys, for the rest; (b) authenticate the whole boot-loader channel with that PROM key and accept unauthenticated commands only after a long period without any valid authenticated command (a recovery timer of, say, several days, which an attacker cannot shorten), so that the escape route opens only when the spacecraft has lost contact for that long; (c) accept the risk for a short mission and monitor `sw_image` and `reboot_count` closely. This volume recommends (a) with the recovery timer of (b) for the authenticated subset: the five harmless commands let the ground diagnose the spacecraft and boot the application at any time, and the PROM key, which no software change can corrupt, keeps recovery possible if the operational keys are lost. Either option changes the restricted command set that O1's recovery cards use, so the change must be reviewed with operations. It also meets Chapter 11's finding S7-DR-27, which asks for memory loads to be accepted in the boot loader so that a spacecraft with two bad images can be recovered: authenticated with the PROM key, those loads stay available to the operators and out of a spoofer's reach.

---

## 16.6 Security in the life cycle

ECSS-E-ST-80C makes security a set of requirements that run through every phase of a space system's life cycle [ECSS-E-80]. For the on-board software the activities fall at the reviews of Chapter 2:

- **Requirements (SRR).** The threat assessment of section 16.2 and the security requirements that follow: authenticated commanding, anti-replay, key storage and change, refusal of S6 access to key regions, secure boot, the recovery path. Each requirement has a verification method like any other.
- **Design (PDR, CDR).** The security architecture: where the check sits in the TC path (FPGA or processor), the key region in the memory map, the order of the security check and FARM-1, the boot-loader channel's rules. The interplay with safety is reviewed here: no safe-mode action may depend on a successful authentication, and no security failure may lock the spacecraft out without a recovery path.
- **Implementation.** Coding rules apply with extra force to the security function (Chapter 14), and the cryptographic code comes from a reviewed library instead of being written by the project.
- **Verification (QR, AR).** Tests with valid and invalid MACs, replayed frames, frames outside the window, frames with a wrong SPI, lost frames with COP-1 retransmission, key change and key loss with recovery through the boot-loader channel, all in SIL and on the flatsat (Chapter 15). An independent review of the security design is worth more here than anywhere else, because the developers' assumptions are exactly what an attacker probes.
- **Operations and disposal.** Key handling procedures, monitoring of rejected frames (a rise in `tc_rej` with valid ground activity is a sign of an attack or a key problem), incident response, and at end of life the passivation and the destruction of ground key material.

Cryptography and FPGA designs can be subject to export control, which L1, *Space Law, Licensing and Export*, treats; the inventory of controlled items in EOSAT-1's software and logic is an input to it. The notice at the front of this book applies to that statement. A spectrum rule bears on the same design. EOSAT-1's beacon is planned in the amateur-satellite band at 437.5 MHz (S8 finding S8-DR-04), where signals may not be encoded to obscure their meaning, with an exception for telecommand, and where the telemetry format is published before launch. Authenticating telecommands with a MAC and leaving all telemetry in clear, as extension E-8 does, is compatible with that rule; encrypting the beacon would not be [TO BE CONFIRMED against the IARU information paper on amateur-satellite coordination and Article 25 of the ITU Radio Regulations].

---

## Summary

An uplink protected only by error-control codes accepts any well-formed telecommand, and the equipment to send one is cheap. CCSDS 350.1-G-3 gives a threat catalogue of eleven threats and a five-step assessment; applied to EOSAT-1 it covers eight telecommand paths, each with at least one mitigation. SDLS adds authentication, encryption or both at the link layer: a security header (SPI, optional IV, sequence number, pad length) after the frame header and a MAC in the trailer, with field lengths held as managed parameters of a security association bound to one virtual channel. EOSAT-1's profile authenticates the application virtual channel with 22 octets per frame (SPI 2, sequence number 4, MAC 16), raising the full-image upload from 1 282.0 s to 1 331.2 s (+3.8 %) and the shortest telecommand's CLTU from 34 to 58 octets, while keeping every frame inside the 1 024-octet limit; forgery by guessing has probability $10^{-34.8}$ per pass. Anti-replay needs a window larger than the longest run of lost frames, and its interplay with COP-1 retransmission is a design decision. Keys are stored where no telemetry or memory dump can read them, changed with a master key, and backed up by a recovery path. The unauthenticated boot-loader channel of E-8 lets a spoofer misuse 15 of its 22 commands; narrowing it to five harmless commands and authenticating the rest with a PROM key is recommended as design-review finding S7-DR-31.

---

## Problems

**16.1** Apply STRIDE to EOSAT-1's service 6 (memory load, dump and check). For each letter, give one threat and one mitigation, and say which threats SDLS authentication does not address.

**16.2** EOSAT-1's anti-replay window is $W = 8$. (a) How many consecutive lost frames can be tolerated? (b) If frames are lost independently with probability 0.01, what is the probability of a run of $W$ losses for $W = 4$, 8 and 16? (c) What does a larger window give an attacker?

**16.3** Should EOSAT-1 encrypt its telemetry? Give two arguments for and two against, and state what a mission would need to change in operations if it did.

**16.4** Write a key-change procedure for EOSAT-1 in steps, with the verification after each step, using the active, standby and master keys of Table 16.3.

**16.5** The operations team sends 200 short telecommands a day (34-octet CLTUs without SDLS, 58 octets with the EOSAT-1 profile). How much uplink time does authentication add per day, and what fraction of the longest pass (570 s) is that?

**16.6** Is leaving the boot loader unauthenticated defensible? Argue using Table 16.5, and propose the smallest change that keeps recovery possible when every key is lost.

**16.7** A mission chooses a 2-octet sequence number and sends 10 000 authenticated frames a day. After how many days does the counter roll over, and what must the mission define for that event?

**16.8** Explain why the TC frame header must be covered by the MAC, giving an attack that would succeed if only the frame data were authenticated.

## Answers

16.1 Open answer; SDLS does not address denial of service by jamming, nor repudiation or disclosure on the ground.
16.2 (a) 7. (b) $10^{-8}$, $10^{-16}$, $10^{-32}$. (c) More recorded-but-unreceived frames remain usable for replay, and frames delayed in the ground network stay valid longer.
16.3 Open answer. For: housekeeping can reveal the spacecraft's state and vulnerabilities to an observer; payload data may have commercial value. Against: encryption adds key management for the downlink and a failure mode in which the ground cannot read telemetry after a key problem, exactly when it is most needed; ocean-colour data are usually published. Operations would need downlink keys in the ground segment, a clear (unencrypted) beacon or safe-mode telemetry, and procedures for key loss.
16.4 Open answer; one sequence is (1) upload the new key encrypted under the master key and verify the S1 completion report; (2) read back the key's check value (a MAC of a known block) and compare on the ground; (3) mark the new key as standby and verify its state in telemetry; (4) send one authenticated no-op under the standby key and verify acceptance; (5) swap active and standby with one command and verify that a no-op under the old key is now rejected; (6) record the change and destroy the old key on the ground after an agreed period.
16.5 9.6 s per day, 1.7 % of a 570 s pass.
16.6 Open answer; the smallest change is to restrict the unauthenticated set to the five harmless commands and authenticate the rest with a key held in the boot PROM.
16.7 6.55 days (65 536 / 10 000); the mission must define the roll-over behaviour (re-keying or a new association before the counter wraps), since CCSDS 355.0-B-2 leaves it to the mission.
16.8 Without the header in the MAC, an attacker could take a valid frame recorded on one virtual channel or spacecraft and resend it with a changed VC identifier or spacecraft identifier, or change the frame sequence number to manipulate FARM-1.

---

## References

Cited by key; full entries in SOURCES.md. [CCSDS-231], [CCSDS-232], [CCSDS-350.1], [CCSDS-355], [ECSS-E-80], [FPRIME-UM]; EOSAT-1 manual `04_obdh.md` §3.2 and §4.2; simulator engine boot-loader gate (`sim/packages/smo-simulator/src/smo_simulator/engine.py`).
