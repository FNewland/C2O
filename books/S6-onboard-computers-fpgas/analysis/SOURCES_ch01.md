# S6 — Sources added in the Chapters 1–4 drafting pass (for the editor to merge into SOURCES.md)

Format as SOURCES.md. One new reference; every other key used in Chapters 1–4 is already in SOURCES.md.

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| ECSS-E-ST-10-02C-R1 | ECSS, *Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. | https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/ | Open | 2026-12-01 | Ch 1 §1.2.2: the four verification methods (test, analysis, review of design, inspection; clause 5.2.2), verification levels and stages (qualification, acceptance, pre-launch, in-orbit; clause 5.2.4). Title, number and date confirmed on the ecss.nl page; clause content confirmed in a reader copy of the 2009 issue (ECSS-E-ST-10-02C, 6 March 2009, https://ecss.nl/standard/ecss-e-st-10-02c-verification/), whose clause numbering Rev.1 keeps. |

## Facts newly drawn from sources already in SOURCES.md (re-read 2026-12-01)

- [GR712RC] product page: 16 KiB I- and D-cache per core with parity and refetch correction; 192 KiB on-chip RAM with EDAC; external EDAC 8-bit BCH (SRAM, PROM) and 16-bit Reed–Solomon (SDRAM), bus options 8+7, 16, 32+16; timer unit with four 32-bit timers including a watchdog; six SpaceWire ports (four on shared pins), two with RMAP targets; DSU via JTAG and SpaceWire; 1.8 V and 3.3 V supplies; CQFP-240; flight models −55 to +125 °C; 180 nm CMOS; GRBOOT flight boot loaders. The SOURCES.md "Supports" entry for [GR712RC] says "EDAC on SDRAM/SRAM/boot memory"; the code types above refine it (see EXTENSIONS_ch04.md).
- [ESA-uP]: LEON3 1.4 DMIPS/MHz, 1.8 CoreMark/MHz, 7-stage pipeline; LEON4 1.7 DMIPS/MHz, 2.1 CoreMark/MHz, branch prediction; LEON2 5-stage; LEON3-FT corrects up to 4 errors per 32-bit word in register file and cache; no scratchpad RAM or cache locking; GR712RC 100 MHz/250 DMIPS, UT699 66 MHz/75 DMIPS, LEON3FT-RTAX 25 MHz/20 DMIPS; ERC32 (SPARC V7, TEMIC/Atmel); AT697F QML-Q; NGMP four LEON4 cores, BCH L2, RS memory EDAC. Page dated 17 October 2011.
- [NOEL-V]: RV32/RV64; HP, GP, GP-lite, MC, MC-lite configurations; 4.03 CoreMark/MHz (HPP64); cache ECC SEC-DED plus 3/4-bit adjacent detection with hardware scrubbing; GPL version in GRLIB excludes FT and high-performance FPU.
- [NASA-SOA-AVIONICS] (web edition dated 19 May 2026): §8.1 robustness measures; §8.2 centralised vs distributed; §8.2.1 COTS-first approach with rad-hard supporting functions, TID range ~1–300 krad; §8.2.2 form factors; Table 8-2 / §8.2.5 buses; Table 8-4 OBC products (rows used in Figure 3.2: Kryten-M3, Sirius OBC, Andes OBC, SP1-S, SP0-S, CDH-110, UMCD, MA61C, CFC-400XS, SDL-25, Centaur SBC). Vendor claims, not verified by NASA.
