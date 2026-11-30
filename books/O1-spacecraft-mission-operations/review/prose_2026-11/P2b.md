# P2b: prose rewrite, Book 2 English chapters 6 to 13

Agent P2b, 29 Nov 2026, following `design/docs/style/PROSE_REWRITE_BRIEF.md`. I read each chapter in full and rewrote sentences in context. Only the eight chapter files and the logs in this folder were changed. I ran no builds, did not touch `cards/` or `build_ops.py`, and committed nothing.

## Files changed and change logs

| Chapter file | Changes logged | Log |
|---|---|---|
| 06_mission_control_system.md | 44 | 06_mission_control_system.md.log.md |
| 07_procedures.md | 21 | 07_procedures.md.log.md |
| 08_planning.md | 21 | 08_planning.md.log.md |
| 09_flight_dynamics.md | 10 | 09_flight_dynamics.md.log.md |
| 10_ground_stations.md | 16 | 10_ground_stations.md.log.md |
| 11_archives_trending.md | 17 | 11_archives_trending.md.log.md |
| 12_phases_readiness.md | 19 | 12_phases_readiness.md.log.md |
| 13_preparing_the_team.md | 16 | 13_preparing_the_team.md.log.md |

Each log entry gives the whole original and rewritten sentence(s), in document order, under the section heading.

## Scanner counts (`python3 design/docs/style/ai_tells_scan.py <file>`), before and after

Category order: A reversal, B not-X-but-Y, C X-not-Y tail, D label-colon, E announced count, F what-matters, G summary closer, H never/always, I in-other-words, J stock words, K paired fragments.

| Chapter | Total before | Total after | Before by category A–K | After by category A–K |
|---|---|---|---|---|
| 06 | 13 | 0 | 2 1 5 0 2 0 0 0 0 3 0 | 0 0 0 0 0 0 0 0 0 0 0 |
| 07 | 12 | 3 | 1 0 8 0 2 0 1 0 0 0 0 | 0 0 1 0 2 0 0 0 0 0 0 |
| 08 | 8 | 0 | 0 2 5 0 1 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 |
| 09 | 4 | 0 | 0 0 2 0 0 0 2 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 |
| 10 | 6 | 0 | 0 1 4 0 0 0 1 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 |
| 11 | 8 | 0 | 1 0 5 0 2 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 |
| 12 | 6 | 1 | 0 0 5 0 0 0 1 0 0 0 0 | 0 0 1 0 0 0 0 0 0 0 0 |
| 13 | 9 | 0 | 0 3 4 0 2 0 0 0 0 0 0 | 0 0 0 0 0 0 0 0 0 0 0 |
| **Total** | **66** | **4** | | |

The four hits left were kept on purpose:
- Ch 7, C: Figure 7.1 caption, "the run ends confirmed, not confirmed or aborted". These are three status names, so it is not a reversal.
- Ch 7, E (×2): "Three questions decide where a procedure belongs" (§7.3.2) and "Three points in its requirements shape practice" (§7.5.1). A numbered or bulleted list follows each one at once. Problem 3 cites "the three questions of §7.3.2", and §7.5.1 goes on to "A fourth requirement".
- Ch 12, C: the Table 12.2 caption, "Durations are planning values, not configuration values". This is a real distinction that readers would otherwise get wrong.

## Em dashes per 1,000 words of prose

"Scanner rate" is the scanner's own figure. It counts the house-style dash in "**Table N.M** — caption" and "**Figure N.M** — caption" lines, which the brief says not to count. "Prose rate" leaves out those caption dashes, plus headings, tables, comments, source/URL lines and reference entries.

| Chapter | Scanner rate before → after | Prose dashes before → after | Prose rate before → after |
|---|---|---|---|
| 06 | 7.15 → 2.64 | 38 → 2 | 4.93 → 0.26 |
| 07 | 2.01 → 2.01 | 1 → 1 | 0.17 → 0.17 |
| 08 | 2.07 → 2.07 | 0 → 0 | 0.00 → 0.00 |
| 09 | 1.32 → 1.33 | 0 → 0 | 0.00 → 0.00 |
| 10 | 2.11 → 2.11 | 0 → 0 | 0.00 → 0.00 |
| 11 | 1.35 → 1.36 | 0 → 0 | 0.00 → 0.00 |
| 12 | 3.63 → 1.82 | 8 → 0 | 1.88 → 0.00 |
| 13 | 4.12 → 1.76 | 8 → 0 | 2.44 → 0.00 |

The prose dashes left are part of quoted titles or card wording, so I kept them:
- Ch 6 §6.3.3: the CCSDS document titles *XML Telemetric and Command Exchange — Version 1.2* and *… (XTCE) — Element Description*.
- Ch 7 §7.4.3: the quoted card text "HOLD — FD polls TT&C and Payload: GO to open the transfer".

In Table 13.3, line 1, I also replaced one dash pair inside the table text with parentheses.

## Integrity checks (original backup compared with the edited file)

- Headings are identical in every chapter (text, level and order).
- Cross-references are the same, with identical counts. I checked §, Table N.M, Figure N.M, Chapter N, `{{card …}}` directives and card IDs (ABC-nnn).
- Length changed by between −0.2 % and +0.1 % per chapter (whole-file word count), well inside ±3 %.
- I left equations, image lines, HTML comments, source lines, references and table contents alone. The one exception is the dash fix in Table 13.3.

## Notes for the French pass and for other agents

- The disclaimer sentence "Vendor products and software named in this chapter are representative examples, not endorsements." (with variants in Ch 6 and Ch 10) is now "… are named in this chapter as representative examples; no endorsement is implied." The same sentence is in other chapters, so the agents working on those may want to use the same wording.
- Some changes affect bold labels inside running text or lists:
  - Ch 7 §7.2.3 no longer opens with "Two design rules follow"; the first rule now begins "As a design rule, …".
  - Ch 8 §8.3.1: the bold slogan "**Book the whole sequence, not the headline.**" is now a plain sentence.
  - Ch 8 §8.3.5: "**The thermal limit binds first**" is no longer bold.
  - Ch 12 §12.2.2: "**Each phase closes with a card, not a meeting.**" is now "**Each phase closes with a card step.**"
  - Ch 13 §13.3.5: "**Certify by duty, not by person.**" is now "**Certify each person for several duties.**"
  - Ch 13 §13.4.3: "**Failures are chosen to test the team, not to beat it.**" is now "**Failures test the team but leave it a way out.**"

  The French bold labels need the matching change.
- None of the Summary tables were changed. Some of their cells still use "X, not Y" wording, such as "completion is not success" (Ch 6), "names not codes" (Ch 7) and "Downlink, not storage, binds" (Ch 8). These are table text, which the brief leaves alone, and the scanner does not scan tables.
