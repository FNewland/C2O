# AP — Book 2 Part V: Appendices B, C and D

Agent AP, 28 Nov 2026. Config read at C2O commit 94106f9 (`sim/configs/eosat1/`, clean when read). I wrote only the files below and did not edit `sim/`, App A, other chapters or the build.

## 1. What was written

| File | Content | Size |
|---|---|---|
| `chapters/21_appendix_b_tm_fdir.md` | One-page print stub: what the online reference holds, where it lives (`<online appendix URL>` token for the author) and how it is produced. Table B.1 is the contents table, so the online tables start at B.2 and every table number in App B is unique. | 399 words, 1 table |
| `scripts/gen_appendix_b.py` | Generator for the online appendix. Reads `telemetry/` (parameters, derived, hk_structures), `monitoring/` (s12, s19), `fdir/` (fault_propagation, procedures), `subsystems/fdir.yaml`, `simulation.yaml` (bus_protection, load_shed), `events/`, `commands/tc_catalog.yaml`, `mcs/limits.yaml`, `mcs/alarm_procedures.yaml`, `aocs/aocs_mode_codes.yaml`, `subsystems/eps.yaml` (power-line order) and the book's `cards/*.yaml` (titles). Read-only. | ~800 lines |
| `online/appendix_b_tm_fdir.md` | Generated output: B.1 parameters by subsystem (name, unit, description, yellow/red, packet, card), B.2 ground-derived quantities, B.3 HK packets, B.4 events, B.5 S12 monitors, B.6 S19 rules, B.7 FDIR (threshold rules, bus-voltage ladder, SoC load-shed stages, fault cascades, recovery escalation, on-board FDIR procedures), B.8 S12/S19 management TCs, B.9 alarm→card. | 23 tables, ~17 k words |
| `chapters/22_appendix_c_simulator.md` | Flying the cards: the software, start-up, positions (Table C.2: position → call-sign → rail pages), console layout (Table C.3: rail pages), voice loops (Table C.4), card field → MCS (Table C.5), an eight-step run of a card, alarms and contingency cards, practice tips, shortcuts (Table C.6). | 3 670 words, about 10 pp |
| `chapters/23_appendix_d_glossary.md` | Table D.1: 117 acronyms. Table D.2: 81 key terms. Each row gives EN, FR and an English definition. | 4 678 words |

### Re-running App B after SIM finishes the PUS renumbering

```
cd design/docs/ops_book
python3 scripts/gen_appendix_b.py            # rewrites online/appendix_b_tm_fdir.md
python3 scripts/gen_appendix_b.py --check    # checks only, writes nothing
```

- **Where the PUS numbers come from.** Service/subtype for every TC is read from `tc_catalog.yaml`: S19 actions and the B.8 table. TM report numbers appear only where the catalogue's own descriptions cite them; `TM(a,b)` is rewritten to `TM[a,b]`. No PUS number is hard-coded, so the renumbering flows through on a re-run.
- **Provenance.** The baseline line prints the C2O commit, and adds "with uncommitted configuration changes" when `sim/configs` is dirty. **Re-run at the frozen baseline commit** before publication.
- **Checks go to stderr.** They cover:
  - S19 rules whose description and action share no word;
  - parameter triggers with no S12 monitor;
  - unknown functions or ids;
  - argument bytes that do not fit the catalogue field types;
  - SoC stage thresholds that disagree between `fault_propagation.yaml` and `simulation.yaml`;
  - any hex left in the output.

## 2. Findings

| # | Where | Finding | Owner / action |
|---|---|---|---|
| F1 | `monitoring/s19_rules.yaml` | The generator flags 5 rules whose action contradicts their description. 1002 "→ FPA cooler off" runs AOCS_CHECK_MOMENTUM. 1003 "→ payload power off" runs AOCS_RW_RAMP_DOWN. 5001 "→ acknowledge" runs HEATER_THRUSTER. 5002 "→ switch CAN bus" runs HEATER_SET_SETPOINT. 6003 "→ verify data" runs PAYLOAD_SET_MODE with no argument. The first four are the KNOWN_MISROUTED rules of ruling 3. **6003 is a fifth that is not in that list.** The online table prints what the rule actually commands and says so under the table. | SIM. Re-run the generator afterwards |
| F2 | `subsystems/fdir.yaml` | The last rule fires on `ttc.pa_temp` > 75 °C at level 1 and calls `safe_mode_eps`. That is EPS safe mode for a PA over-temperature, which looks wrong next to S19 4002 (PA off) and the PA cascade (reduce TX power). It is printed as configured. | SIM / author |
| F3 | `fdir/procedures/aocs_safe_mode_recovery.yaml`, `load_shed_stage2.yaml` | Printed as configured, but worth a look: AOCS Safe Mode Recovery ramps all wheels to 1 200 rpm, and Load Shed Stage 2 switches the OBC heater off. | SIM (check only) |
| F4 | `chapters/07_procedures.md` l. 376 | Says hexadecimal identifiers "appear only in the online telemetry reference (Appendix B)". As briefed, App B now carries **no** hex IDs. | D3: change to "appear nowhere in the book; the simulator configuration holds them" |
| F5 | `chapters/18_contingency_cards.md` l. 66 | Says "the full step table for every quick card exists in the simulator's procedure set and in the online reference (Appendix B)". App B has no procedures. | Ch 18 owner: drop "and in the online reference (Appendix B)", or tell me to add the procedures (much larger) |
| F6 | `chapters/12_phases_readiness.md` l. 255 | "The full mapping of on-board rules to cards is in Appendix B." This is now true: B.5 and B.6 carry a Card column taken from `mcs/alarm_procedures.yaml`. | none |
| F7 | `telemetry/parameters.yaml` | 42 of 458 parameters have no description (for example `aocs.att_error`) and print "—". Some descriptions still carry simulator-internal wording ("MEKF", "secular fidelity mode", "archive slope"). The generator strips config-file names, work-package tags, function numbers, SIDs and hex IDs. It keeps 11 hex **values** that are codes or bitmasks (gyro-cal failure codes `0x0A01…07`; masks `0xDF`, `0x0F`, `0x07`; `0xFFFFFFFF`). | SIM: fill in the descriptions; reword the codes in words if wanted |
| F8 | `events/event_catalog.yaml` | `AOCS_FAST_LOOP_BYPASSED` is a simulator-fidelity event, not spacecraft behaviour, but it is listed because nothing marks it as instructor-only. `PROP_SPEED_CLAMPED` is excluded because its description says "instructor-facing". | SIM: mark simulator-only events (for example `visibility: instructor`) |
| F9 | `sim/docs/OPERATIONS_GUIDE.md` §Quick Start and `orbit_north/week3/student_tool_reference.md` | Both are stale against the code, so App C was written from the code and `start.sh` instead (see §3). The guide gives session paths, ports 8080/5678 and an old tab list. The tool reference describes GUIDED and REPORTS buttons in the top bar, which have gone, and says the FD gives a second key on critical commands. In the code, the holder presses twice within 8 s, and the FD's GO is procedural. | SIM / course (not for this book) |
| F10 | MCS FDIR page | Its button labels carry PUS numbers ("REPORT MONITORS (12,12)", "ENABLE MONITORING (12,1)"), which will change with the renumbering. App C deliberately quotes no PUS numbers from the UI. | SIM: update labels with the renumbering |
| F11 | App C §C.6 | App C says the simulator's copy of a procedure "sends the same commands and checks the same limits" as the card. That holds only once the ruling-3 backport of card corrections into `sim/` procedures is done. | Check after SIM; reword if the backport is partial |

## 3. Sources

**App B.** Only the config files listed in §1. Card titles come from `cards/*.yaml`.

**App C.** All checked against the code at 94106f9:

| Topic | Source |
|---|---|
| Start-up options and ports | `sim/start.sh` header and argument parser; `sim/README.md` |
| Top bar, situation strip, drawer tabs, help-panel shortcuts | `smo-mcs/static/modern/index.html` |
| Rail pages, position titles, rail filtering | `mcs.js` (RAIL, PAGE_TO_CLASSIC) |
| Command builder; critical arm and send within 8 s | `mcs.js` page-cmd and armButton |
| Procedure runner controls | `mcs.js` page-proc |
| Done / Failed / Skip, Capture values, Record decision | `smo-common/ui/procard.js` |
| Alarm row ACK and card button | `smo-common/ui/components.js` |
| FDR page | `mcs.js` page-fdir |
| Seats | `OPERATIONS_GUIDE.md` §Console seats |
| Voice loops, key states, Space push-to-talk, latch | `configs/eosat1/voice/voice_loops.yaml`; `static/modern/voice.js` and `voice-dock.js` |
| Rail per position | `mcs/positions.yaml` `visible_tabs` |
| Initial state (bootloader, beacon) | `mission.yaml` `start_in_bootloader` |
| Repository URL and licence | `LICENSE.md`; Book 1 App A (same repository) |

**App D.**

- **Acronym list:** a scan of chapters 01–19 and all card EN text. Every acronym used three or more times is covered, plus the less frequent ones that matter for operations. Organisations and missions that appear only inside reference entries are left out.
- **French terms,** in this order of preference:
  1. `video/lexicon/acronyms.yaml`. `video/lexicon/fr.yaml` is a pronunciation file with no translations, so it gave none;
  2. the series bilingual glossary `sim/tools/i18n/glossary.csv` (1 580 terms, sourced CNES/JO/ESA/usage);
  3. the book's own FR strings in `build_ops.py`: "fiche d'exploitation", "mise en service", "boucle DV", "ATTENTE";
  4. Ch 4 Table 4.2a for the FR call-signs;
  5. standard French terminology for the rest.
- **External facts checked:**
  - SatNOGS = Satellite Networked Open Ground Station (Libre Space Foundation): Wikipedia, https://en.wikipedia.org/wiki/SatNOGS.
  - The ODM family is OPM, OMM, OEM and OCM, with OCM = Orbit Comprehensive Message: CCSDS 502.0-B-3 / ISO 26900:2024 summary, https://jochimmaene.github.io/ccsds-ndm/ccsds-books/odm.html.
  - TraCSS = Traffic Coordination System for Space, US Office of Space Commerce: https://space.commerce.gov/traffic-coordination-system-for-space-tracss.
  - From the config: the beacon at 437.5 MHz (`ttc.yaml`) is in the UHF amateur-satellite band.
  - From the chapter references: ISO 15396 and ISO 24113 are the ISO standards cited in Ch 10 and Ch 19.

## 4. Numbers used

| Number | Value | Source |
|---|---|---|
| Monitoring definitions / event-action rules / rules enabled | 41 / 30 / 29 | `s12_definitions.yaml`, `s19_rules.yaml` (generated). This agrees with Ch 15 l. 148. |
| Spacecraft parameters shown / ground-derived / simulator-only / placeholders | 394 / 28 / 33 / 14 | `parameters.yaml` + `derived.yaml` (generated) |
| Bus-voltage ladder | 28.4, 27.7, 26.1, 25.9 V; line levels 28.4/27.8/27.2/26.5/26.1 V; restore +0.5 V | `simulation.yaml` `eps.bus_protection`, `eps.load_shed` (generated; SoC % from the inline comments) |
| SoC load-shed stages | 30 / 20 / 10 % | `simulation.yaml` `soc_stage_thresholds_pct` (generated) |
| Default addresses | 8090 welcome, 9090 MCS, 9091 planner, 8095 docs | `start.sh`, `README.md` (App C, Table C.1) |
| Critical-command arm window | "a few seconds" in the text (8 s in code) | `mcs.js` armButton |
| Desk request window | "a minute" (60 s) | OPERATIONS_GUIDE §Console seats |
| UHF band | 300 MHz – 3 GHz | ITU band definition (App D) |

## 5. French terms I am unsure of (App D)

| EN | FR used | Doubt / alternative |
|---|---|---|
| commissioning | mise en service (recette en orbite) | Glossary marks "recette en orbite" as contested; the book's FR build uses "Mise en service". Both are given. |
| safe mode | mode survie | Contested in the glossary. "Mode de sauvegarde" or "mode sûr" are also heard; the cards already use "mode survie". |
| voice loop | boucle vocale | Contested. "Boucle de conférence" or "réseau voix" are ESA/CNES alternatives. |
| contingency | contingence | Anglicism, though CNES/ESA French ops use it. |
| shelve (alarm) | mettre en attente | From the glossary, but it clashes with hold = "attente (HOLD)". "Inhiber temporairement" is a possible alternative. |
| CRR | revue des résultats de mise en service | My rendering; I found no official ECSS French title. |
| MCR | salle de contrôle principale | My rendering of ESOC's "main control room". |
| ARB | commission d'examen des anomalies | Glossary (P3). "Comité d'anomalies" is also used. |
| procedure runner | exécuteur de procédures | Mine. "Automate de procédures" is possible. |
| command stack | pile de commandes | Mine. |
| derived parameter | paramètre dérivé | Mine (standard). |
| precondition | condition préalable | Mine. The glossary has no entry; "prérequis" is used in the FR procedures. |
| logbook (console log) | journal de bord (journal de console) | The MCS FR UI says "Journal de bord" for the logbook and "Journal" for the console log; "journal de console" is mine. |
| shift | quart (équipe de quart) | Mine. "Vacation" or "équipe" are heard in French centres. |
| abort | interruption (ABORT) | Mine. The cards keep the English ABORT pill. |
| disposal | retrait de service | Glossary. "Fin de vie / mise au rebut" are alternatives. |
| de-orbit / re-entry / passivation | désorbitation / rentrée atmosphérique / passivation | Standard, but not in the glossary. |
| SSA | surveillance de l'espace | "Connaissance de la situation spatiale" is also used (FR defence usage). |
| detumbling | amortissement des vitesses angulaires | Contested in the glossary; CNES often leaves it in English. |
| FR expansions of OCM, OMM, OEM, OPM, CLTU, SLE, SGP4, XTCE, PLUTO, LLIS, TraCSS, FAA, GSOC, SCOS-2000 | (as printed) | My descriptive renderings. The acronyms stay English; no official FR expansions were found. |
| FDYN / PAY call-signs FR | DYN / CU | From Ch 4 Table 4.2a, which is still provisional per T1 Q1. |

## 6. Questions for the author

| # | Question |
|---|---|
| Q1 | Give the online URL for App B (token `<online appendix URL>` in `21_…md`). Should it live beside the PDFs on the C2O site, or in the repository (`design/docs/ops_book/online/`)? |
| Q2 | App B carries no hex IDs, as briefed. Some readers (the course, the VR teams) may want the IDs. Should a second, ID-bearing version be generated for the simulator documentation instead? `sim/docs/PARAMETER_MAP.md` already exists for that. |
| Q3 | App C gives the public repository path `https://github.com/FNewland/C2O/tree/main/sim`, matching Book 1 App A. Is `sim/` public on that repository? |
| Q4 | App C names the default local ports. Keep them, or point only to the welcome page? |
| Q5 | App D: the series glossary has 1 580 terms. Do you want App D extended toward the full operations vocabulary, about 8 pp as planned (it is now about 6–7 pp), or kept to what Chapters 1–19 use? |

## 7. For memory (main session to decide)

- The series EN/FR glossary used for French terms lives at `sim/tools/i18n/glossary.csv`, with a copy in `design/tools/i18n/`. It has 1 580 terms with sources, and it is where contested French terms are marked. Learned from the repository.
- The Book 2 online appendix generator is `design/docs/ops_book/scripts/gen_appendix_b.py`, and it must be re-run at the frozen baseline. Learned from this task.
