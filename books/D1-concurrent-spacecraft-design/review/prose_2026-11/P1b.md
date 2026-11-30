# Prose rewrite P1b: Book 1, Chapters 9–12 (English)

Agent P1b, 29 Nov 2026, following `design/docs/style/PROSE_REWRITE_BRIEF.md`. Each chapter was read in full and rewritten sentence by sentence in context. No builds were run and nothing was committed.

Change logs for the French pass:

- `09_power_and_thermal.md.log.md` (51 changes)
- `10_aocs.md.log.md` (34 changes)
- `11_communications.md.log.md` (33 changes)
- `12_structures_propulsion_obdh.md.log.md` (45 changes)

## Scanner counts (`python3 design/docs/style/ai_tells_scan.py <file>`)

| Chapter | Before: hits by pattern | After: hits | Scanner em-dash rate, before → after (per 1000 words) |
|---|---|---|---|
| 09 Power and thermal | C 5, G 1 (6) | 0 | 7.53 → 2.49 |
| 10 AOCS | A 1, C 2, G 1 (4) | 0 | 6.92 → 2.81 |
| 11 Communications | C 1, G 1, J 1 (3) | 0 | 7.06 → 3.27 |
| 12 Structures, propulsion, OBDH | C 1, G 1 (2) | 0 | 8.21 → 3.43 |

The scanner's dash rate also counts dashes in places the brief puts out of scope: headings (which must not change), the caption lead "**Table/Figure N.M** —", and the titles of worked-example and key-equation boxes ("**Worked example — …**", "**Key equations — …**"). The breakdown below separates them. Prose words are the scanner's count.

| Chapter | Prose words (after) | Running-prose dashes, before → after | Box-title dashes (kept) | Rate with box titles counted, before → after | Headings + caption leads (out of scope) |
|---|---|---|---|---|---|
| 09 | 8 449 | 43 → 0 | 10 | 6.24 → 1.18 | 4 + 6 |
| 10 | 7 484 | 29 → 0 (including 1 in a caption body) | 11 | 5.33 → 1.47 | 6 + 4 |
| 11 | 7 343 | 28 → 0 (including 2 in caption bodies) | 8 | 4.88 → 1.09 | 6 + 7 |
| 12 | 9 328 | 45 → 0 | 7 | 5.55 → 0.75 | 9 + 3 |

Running prose now has no em dashes in any of the four chapters. Counting the kept box titles as prose gives 0.75–1.47 per 1000 words, close to the target of about 1. Dashes in source lines, reference titles and image alt text were left alone, as the brief requires.

## What changed

- **Em dashes:** replaced with commas, colons, semicolons, parentheses or a second sentence. Worked-example step labels "**Step N — X:**" became "**Step N: X**", the form the key-equation boxes already use.
- **Label reveals removed:** the four "**Key insight:**" blocks in these chapters (Ch 9 §9.5, Ch 10 §10.4.1, Ch 12 §12.1.6, Ch 12 §12.6) and "Key finding", "Key design insight", "Design insight", "Key lesson", "Design philosophy" and "The fundamental question". Each is now an ordinary sentence or carries a neutral run-in label ("Choosing the ratio:").
- **Summary closers removed:** "This is why magnetorquers are essential companions to reaction wheels" (the brief's own example), "This is why white paint…", "This is why Ka-band…", "This is why circular polarisation…", "This is why high-Isp systems…", "This is the central constraint…", "This demonstrates that…", "Forcing these decisions is exactly what…". In each case the consequence is now joined to the reasoning.
- **Reversal frames removed:** "this is not a limitation — it is a feature", "the open item is the allocation, not the array", "a screening tool, not a design tool", "the channel, not the power, is the limit", "These local modes, not the overall structural mode…", "trade studies inform, but do not dictate", "not endorsements" (three chapter notes) and similar. One real misconception keeps its contrast, said once and plainly: FSPL "involves no absorption, and no energy is lost".
- **Aphorisms and cadence:** removed "CMGs are 'torque machines'; reaction wheels are 'momentum machines'", "Magnetic cleanliness matters.", "differs from LEO in kind rather than degree", "the moment real components replace parametric estimates is the moment the budgets change", "This is the sweet spot", and the triplet "Nothing burns, nothing is heated and nothing reacts".
- **Stock and evaluative words:** "paramount" (table text, Ch 9), "robust" (non-technical use, Ch 11), "massively oversized/over-designed" (replaced by the numbers: about 30× the eclipse energy, margins of about 250), "excellent", "critical implication", and one exclamation mark.

The announced counts with a list straight after them ("Three cell-level failures shape…", "This is justified by three factors:") were kept, as the brief allows. Headings, table and figure numbers, equations, card directives, image lines, source lines, references and cross-references are unchanged: heading lists are identical before and after, and every §/Table/Figure/Chapter reference is still present. Lengths changed by less than 0.1 % per chapter (09: 11 625 → 11 622 words; 10: 10 253 → 10 258; 11: 10 624 → 10 625; 12: 13 908 → 13 906).

## Content issues noticed (not changed: outside a prose pass)

1. **Ch 10 §10.4 and Ch 12 §12.5.3:** the pointing budget compares a 1σ RSS (0.023°, built from 1σ inputs) directly with a 0.1° (3σ) requirement and reports a 77 % margin. At 3σ the total is about 0.069°, which gives about 31 % margin.
2. **Ch 9, Problem 7:** cites "the 7.8 °C linear estimate" of the eclipse cool-down. The worked example it refers to gives 6.9 °C.
3. **Ch 12, Problem 1:** asks why a MoS of several hundred "does not mean the structure is over-designed", while the original Key-insight block called the rails "massively over-designed". The rewrite drops that phrase, which removes the contradiction. The author may want to confirm the problem's intent.
